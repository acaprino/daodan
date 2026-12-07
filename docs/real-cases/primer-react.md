# Primer React workspace (`primer-react`)

Written by `python tests/references/case_pages.py` from the references in `examples/primer-react/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/primer/react |
| commit | ed62894b21a6aec190ce2feb390efc3a0cb853e6 |
| licence | MIT |
| why | React design system with npm workspaces for CSS Modules and styled components, Storybook, browser tests, three examples and an MCP documentation companion. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 15 |
| flows | 6 |
| flow steps | 27 |
| modules | 14 |
| entry points | 9 |
| routes joined to callers | 3 |
| external calls | 1 |
| stores | 2 |
| declared commands | 50 |
| proposed commands | 0 |
| environment variables | 6 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primer React workspace | applicazione |  |  | npm workspace groups the React libraries, examples, build tools and MCP package. | `[{"at": "package.json:4", "has": "\"workspaces\":"}]` | . |  |  |  |  |
| React developer | attore | external |  | Uses Primer in an app or develops and examines the library in Storybook. | `[{"at": "README.md:34", "has": "npm install @primer/react"}]` |  |  |  |  |  |
| Primer Button | funzionalità |  | Primer React workspace | Button delegates to a native ButtonBase with CSS Modules, accessibility attributes and loading behaviour. | `[{"at": "packages/react/src/Button/Button.tsx:8", "has": "as=\"button\" type=\"button\""}]` | packages/react/src/Button |  |  |  |  |
| Primer theme and base styles | funzionalità |  | Primer React workspace | ThemeProvider provides color settings and BaseStyles applies shared CSS in a consumer tree. | `[{"at": "packages/react/src/ThemeProvider.tsx:51", "has": "<ThemeProviderBase"}]` | packages/react/src/ThemeProvider.tsx, packages/react/src/BaseStyles.tsx, packages/styled-react/src |  |  |  |  |
| Browser example apps | schermata |  | Primer React workspace | Next.js and Vite examples demonstrate component use across CSS Modules and styled package entry points. | `[{"at": "examples/nextjs/src/app/page.tsx:4", "has": "<Button>Hello world</Button>"}]` | examples/codesandbox, examples/nextjs, examples/theming |  |  |  |  |
| Theme preference control | funzionalità |  | Primer React workspace | The Next theming example changes the document color mode and submits a preference. | `[{"at": "examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:21", "has": "/api/color-preference"}]` | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx |  |  |  |  |
| Next.js preference endpoint | funzionalità |  | Primer React workspace | The example's Next route accepts light or dark and returns a preference cookie. | `[{"at": "examples/theming/src/app/api/color-preference/route.ts:45", "has": "response.cookies.set('color-preference'"}]` | examples/theming/src/app/api/color-preference/route.ts |  |  |  |  |
| Browser color preference cookie | entità |  | Primer React workspace | The browser sends the color preference back on later requests. | `[{"at": "examples/theming/src/app/layout.tsx:12", "has": "cookieStore.get('color-preference')"}]` | examples/theming/src/app/api/color-preference/route.ts, examples/theming/src/app/layout.tsx |  |  |  |  |
| Storybook catalogues | schermata |  | Primer React workspace | Storybook serves the core and styled story sets for development and browser fixtures. | `[{"at": "packages/react/.storybook/main.ts:33", "has": "@storybook/react-vite"}]` | packages/react/.storybook, packages/styled-react/.storybook |  |  |  |  |
| Workspace package build | funzionalità |  | Primer React workspace | Turbo coordinates package tasks. The core build generates CSS module types, bundles and produces component and hook metadata. | `[{"at": "packages/react/script/build:12", "has": "npx rolldown -c"}]` | packages/react/script, packages/styled-react/script, script, turbo.json |  |  |  |  |
| Generated package and Storybook assets | filesystem |  | Primer React workspace | Build emits package metadata and can assemble a static Storybook preview in docs/public. | `[{"at": "script/build-storybook:14", "has": "../../docs/public/storybook"}]` | script/build-storybook, packages/react/script/components-json, packages/react/script/hooks-json |  |  |  |  |
| Vitest and Playwright checks | funzionalità |  | Primer React workspace | Vitest runs package projects and browser component tests. Separate Playwright suites use Storybook stories for visual and accessibility checks. | `[{"at": "packages/react/vitest.config.browser.mts:51", "has": "provider: playwright()"}]` | e2e, vitest.config.mts, packages/react/src/Button/__tests__/Button.test.tsx |  |  |  |  |
| Primer documentation MCP server | funzionalità |  | Primer React workspace | Node stdio MCP service uses the generated component index and retrieves published component documentation. | `[{"at": "packages/mcp/src/transports/stdio.ts:4", "has": "serveStdio(createServer)"}]` | packages/mcp |  |  |  |  |
| Primer public documentation | servizio o API | external |  | The public Primer site supplies docs text to the MCP package. | `[{"at": "packages/mcp/src/server.ts:150", "has": "https://primer.style"}]` |  | provider | Published design system documentation | HTTPS |  |
| Github Actions | servizio o API | external |  | CI installs the locked workspace and checks React version variants, examples, metadata and source tests. | `[{"at": ".github/workflows/ci.yml:138", "has": "run: npm ci"}]` |  | provider | Repository build and test automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Render a Primer Button

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | React developer, Browser example apps, Primer theme and base styles, Primer Button |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The consuming app renders a Button. |

**Effects**

| node | what |
| --- | --- |
| Primer Button | ButtonBase provides the native control, class and accessible loading state. Loading suppresses the click callback. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Browser example apps | Open the Next.js example | attiva | examples/nextjs/package.json:8 | "develop": "next" |
| 2 | Browser example apps | Primer theme and base styles | Provide the theme and base styles | chiama | examples/nextjs/src/app/layout.tsx:16 | <ThemeProvider colorMode= |
| 3 | Browser example apps | Primer Button | Render a Button from the React package | chiama | examples/nextjs/src/app/page.tsx:4 | <Button>Hello world</Button> |
| 4 | Primer Button | React developer | Forward onClick when the button is not loading | trasferisce | packages/react/src/Button/ButtonBase.tsx:135 | onClick={loading ? undefined : onClick} |

### Save and restore the example theme

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | React developer, Theme preference control, Primer theme and base styles, Next.js preference endpoint, Browser color preference cookie, Browser example apps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | React developer | A user changes the color preference in the Next.js theming example. |

**Effects**

| node | what |
| --- | --- |
| Browser example apps | The theme changes in the browser. The server renders with the saved cookie on a later request. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Theme preference control | Use the theme preference control | attiva | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:12 | Toggle theme preference |
| 2 | Theme preference control | Primer theme and base styles | Update the active color mode | chiama | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:19 | setColorMode(nextColorMode) |
| 3 | Theme preference control | Next.js preference endpoint | Post the selected mode to the example route | chiama | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:21 | /api/color-preference |
| 4 | Next.js preference endpoint | Browser color preference cookie | Set the color preference cookie | scrive | examples/theming/src/app/api/color-preference/route.ts:45 | response.cookies.set |
| 5 | Browser color preference cookie | Browser example apps | Restore the preference server-side | legge | examples/theming/src/app/layout.tsx:12 | cookieStore.get('color-preference') |
| 6 | Browser example apps | Primer theme and base styles | Initialize context using the restored color mode | trasferisce | examples/theming/src/app/layout.tsx:27 | <ThemeProvider colorMode={colorMode} contextOnly> |

### Explore component stories

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | React developer, Storybook catalogues, Primer theme and base styles, Primer Button |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The contributor starts Storybook at the workspace root. |

**Effects**

| node | what |
| --- | --- |
| Storybook catalogues | ThemeProvider and BaseStyles decorate stories and the Button playground exposes component props. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Storybook catalogues | Start the documented local component catalogue | attiva | contributor-docs/CONTRIBUTING.md:62 | npm start |
| 2 | Primer theme and base styles | Storybook catalogues | Wrap story content in the theme | trasferisce | packages/react/.storybook/preview.jsx:300 | <ThemeProvider |
| 3 | Primer Button | Storybook catalogues | Expose a Button playground | trasferisce | packages/react/src/Button/Button.stories.tsx:14 | <Button {...args}> |

### Bundle packages and static Storybook docs

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | React developer, Workspace package build, Generated package and Storybook assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | The maintainer launches the package build or static docs wrapper. |

**Effects**

| node | what |
| --- | --- |
| Generated package and Storybook assets | The React build provides runtime exports and generated metadata. The docs wrapper produces a static Storybook and a landing page. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Workspace package build | Build the workspace libraries and tools | chiama | package.json:13 | turbo run build |
| 2 | Workspace package build | Generated package and Storybook assets | Generate the component metadata | scrive | packages/react/script/build:15 | npm run build:components.json |
| 3 | Workspace package build | Generated package and Storybook assets | Write static Storybook assets to docs/public | scrive | script/build-storybook:14 | ../../docs/public/storybook |
| 4 | Workspace package build | Generated package and Storybook assets | Copy the static landing page | scrive | script/build-storybook:17 | ../../docs/public/index.html |

### Check browser behaviour and visual output

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Primer React workspace, Workspace package build, Vitest and Playwright checks, Primer Button, Storybook catalogues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | The CI workflow builds and runs Vitest. Separate browser jobs use built Storybook fixtures. |

**Effects**

| node | what |
| --- | --- |
| Vitest and Playwright checks | Vitest checks Button behaviour in Chromium and the browser suite compares screenshots of button variants. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Primer React workspace | Install the npm lockfile dependencies | attiva | .github/workflows/ci.yml:138 | npm ci |
| 2 | Github Actions | Workspace package build | Build before running tests | attiva | .github/workflows/ci.yml:142 | npm run build |
| 3 | Github Actions | Vitest and Playwright checks | Run Vitest in the Playwright CI image | attiva | .github/workflows/ci.yml:147 | npm test -- --retry=1 |
| 4 | Vitest and Playwright checks | Primer Button | Verify the Button preserves the callback | chiama | packages/react/src/Button/__tests__/Button.test.tsx:85 | await userEvent.click(button) |
| 5 | Vitest and Playwright checks | Storybook catalogues | Visit the Button story for visual comparison | chiama | e2e/components/Button.test.ts:183 | await visit(page |
| 6 | Storybook catalogues | Vitest and Playwright checks | Compare browser output to the snapshot | trasferisce | e2e/components/Button.test.ts:191 | toHaveScreenshot |

### Look up component documentation through MCP

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | React developer, Primer documentation MCP server, Generated package and Storybook assets, Primer public documentation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | React developer | An MCP host launches the Primer package over stdio. |

**Effects**

| node | what |
| --- | --- |
| React developer | The MCP tool maps a component name to its public docs and returns the text when available. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | React developer | Primer documentation MCP server | Connect an MCP client over stdio | chiama | packages/mcp/src/transports/stdio.ts:4 | serveStdio(createServer) |
| 2 | Generated package and Storybook assets | Primer documentation MCP server | Read the bundled component index | legge | packages/mcp/src/primer.ts:1 | @primer/react/generated/components.json |
| 3 | Primer documentation MCP server | Primer public documentation | Fetch published component docs text | chiama | packages/mcp/src/server.ts:151 | await fetch(llmsUrl) |
| 4 | Primer documentation MCP server | React developer | Return the docs text content | trasferisce | packages/mcp/src/server.ts:158 | text: llmsText |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | examples/codesandbox | examples/codesandbox/package.json |
| npm-package | examples/nextjs | examples/nextjs/package.json |
| npm-package | examples/theming | examples/theming/package.json |
| npm-package | packages/canvas | packages/canvas/package.json |
| npm-package | packages/doc-gen | packages/doc-gen/package.json |
| npm-package | packages/mcp | packages/mcp/package.json |
| npm-package | packages/postcss-preset-primer | packages/postcss-preset-primer/package.json |
| npm-package | packages/react | packages/react/package.json |
| npm-package | packages/react-compiler-check | packages/react-compiler-check/package.json |
| npm-package | packages/rolldown-plugin-import-css | packages/rolldown-plugin-import-css/package.json |
| npm-package | packages/rolldown-plugin-preserve-directives | packages/rolldown-plugin-preserve-directives/package.json |
| npm-package | packages/styled-react | packages/styled-react/package.json |
| npm-package | packages/vitest-config | packages/vitest-config/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| primer |  | . | npm | package.json | package-lock.json | typescript, javascript | npm, turborepo, vitest, playwright | no | Workspace root: npm workspaces and Turborepo scripts, Vitest and Playwright configuration, repository scripts. |
| codesandbox | web | examples/codesandbox | npm | examples/codesandbox/package.json | package-lock.json | typescript | npm, react, vite | yes | Vite example app that uses @primer/react, the template of the CodeSandbox example. |
| example-nextjs | web | examples/nextjs | npm | examples/nextjs/package.json | package-lock.json | typescript | npm, next.js, react | yes | Next.js example app that uses @primer/react. |
| example-theming | web | examples/theming | npm | examples/theming/package.json | package-lock.json | typescript | npm, next.js, react | yes | Next.js example app that shows theming with @primer/react and a color preference cookie. |
| @primer/react-canvas | library | packages/canvas | npm | packages/canvas/package.json | package-lock.json | typescript | npm | no | Prebundled build of @primer/react for canvas extensions, used through an import map without a build step. |
| @primer/doc-gen | cli | packages/doc-gen | npm | packages/doc-gen/package.json | package-lock.json | typescript | npm | yes | Documentation generator for the Primer Design System: derives and validates component docs from TypeScript types (the doc-gen binary). |
| @primer/mcp | service | packages/mcp | npm | packages/mcp/package.json | package-lock.json | typescript, javascript | npm, node.js, model context protocol, rolldown | yes | MCP server that connects AI tools to the Primer Design System over stdio. |
| postcss-preset-primer | plugin | packages/postcss-preset-primer | npm | packages/postcss-preset-primer/package.json | package-lock.json | typescript | npm | no | PostCSS preset with the plugins and mixins used for Primer. |
| @primer/react | library | packages/react | npm | packages/react/package.json | package-lock.json | typescript, javascript | npm, react, vite, storybook, rolldown | no | React implementation of GitHub's Primer Design System, with its Storybook. |
| @primer/react-compiler-check | library | packages/react-compiler-check | npm | packages/react-compiler-check/package.json | package-lock.json | typescript | npm | no | Checks whether a source file compiles with React Compiler, used by the lint script of @primer/react. |
| rolldown-plugin-import-css | plugin | packages/rolldown-plugin-import-css | npm | packages/rolldown-plugin-import-css/package.json | package-lock.json | typescript | npm | no | Rolldown plugin that emits the generated CSS beside transformed CSS Modules, used in the build of @primer/react. |
| rolldown-plugin-preserve-directives | plugin | packages/rolldown-plugin-preserve-directives | npm | packages/rolldown-plugin-preserve-directives/package.json | package-lock.json | typescript | npm | no | Rolldown plugin that keeps module directives such as 'use client' in the built files. |
| @primer/styled-react | library | packages/styled-react | npm | packages/styled-react/package.json | package-lock.json | typescript, javascript | npm, react, vite, storybook, rolldown | no | Styled-components variants of Primer React components, with their Storybook. |
| @primer/vitest-config | library | packages/vitest-config | npm | packages/vitest-config/package.json | package-lock.json | typescript | npm | no | Shared Vitest configuration, setup and flaky-test reporter of the workspace. |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| workspace-dependency | codesandbox | @primer/react | Selected from the local npm workspace in package-lock.json. | examples/codesandbox/package.json:17 |
| workspace-dependency | codesandbox | @primer/styled-react | Selected from the local npm workspace in package-lock.json. | examples/codesandbox/package.json:18 |
| workspace-dependency | example-nextjs | @primer/react | Selected from the local npm workspace in package-lock.json. | examples/nextjs/package.json:13 |
| workspace-dependency | example-nextjs | @primer/styled-react | Selected from the local npm workspace in package-lock.json. | examples/nextjs/package.json:14 |
| workspace-dependency | example-theming | @primer/react | Selected from the local npm workspace in package-lock.json. | examples/theming/package.json:14 |
| workspace-dependency | @primer/react-canvas | @primer/react | Selected from the local npm workspace in package-lock.json. | packages/canvas/package.json:26 |
| workspace-dependency | @primer/mcp | @primer/react | Selected from the local npm workspace in package-lock.json. | packages/mcp/package.json:44 |
| workspace-dependency | @primer/mcp | @primer/vitest-config | Selected from the local npm workspace in package-lock.json. | packages/mcp/package.json:51 |
| workspace-dependency | @primer/react | @primer/doc-gen | Selected from the local npm workspace in package-lock.json. | packages/react/package.json:107 |
| workspace-dependency | @primer/react | @primer/react-compiler-check | Selected from the local npm workspace in package-lock.json. | packages/react/package.json:108 |
| workspace-dependency | @primer/react | postcss-preset-primer | Selected from the local npm workspace in package-lock.json. | packages/react/package.json:158 |
| workspace-dependency | @primer/react | rolldown-plugin-import-css | Selected from the local npm workspace in package-lock.json. | packages/react/package.json:169 |
| workspace-dependency | @primer/react | rolldown-plugin-preserve-directives | Selected from the local npm workspace in package-lock.json. | packages/react/package.json:170 |
| workspace-dependency | @primer/react-compiler-check | @primer/vitest-config | Selected from the local npm workspace in package-lock.json. | packages/react-compiler-check/package.json:15 |
| workspace-dependency | @primer/styled-react | @primer/react | Selected from the local npm workspace in package-lock.json. | packages/styled-react/package.json:47 |
| workspace-dependency | @primer/styled-react | postcss-preset-primer | Selected from the local npm workspace in package-lock.json. | packages/styled-react/package.json:56 |
| workspace-dependency | @primer/styled-react | rolldown-plugin-preserve-directives | Selected from the local npm workspace in package-lock.json. | packages/styled-react/package.json:64 |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/ci.yml:1, .github/workflows/vrt-reports.yml:37 |
| Primer public documentation | servizio o API |  | packages/mcp/src/server.ts:150 |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Core package exports | @primer/react | packages/react/src/index.ts |
| Styled package exports | @primer/styled-react | packages/styled-react/src/index.tsx |
| Next.js example | example-nextjs | examples/nextjs/src/app/page.tsx:3 |
| Themed example | example-theming | examples/theming/src/app/layout.tsx:10 |
| Vite entry | codesandbox | examples/codesandbox/src/main.tsx:7 |
| MCP stdio server | @primer/mcp | packages/mcp/src/transports/stdio.ts:4 |

### test

| module | at |
| --- | --- |
| @primer/react | packages/react/src/Button/__tests__/Button.test.tsx:75 |
| primer | e2e/components/Button.test.ts:182 |
| @primer/mcp | packages/mcp/src/server.test.ts:585 |

## 10. Routes and their callers

| method | path | what | handler | caller |
| --- | --- | --- | --- | --- |
| POST | /api/color-preference | Accept a light or dark preference and set the example cookie. | examples/theming/src/app/api/color-preference/route.ts:4 | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:21 |
| RPC | get_component | Retrieve public component documentation over stdio. | packages/mcp/src/server.ts:128 | packages/mcp/src/server.test.ts:585 |
| RPC | list_components | List components from generated package metadata. | packages/mcp/src/server.ts:106 | packages/mcp/src/server.test.ts:359 |

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTPS GET | Primer public documentation | packages/mcp/src/server.ts:151 | Read the public component llms.txt document |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Browser color preference cookie | HTTP cookie | examples/theming/src/app/api/color-preference/route.ts:45 | examples/theming/src/app/layout.tsx:12 | examples/theming/src/app/api/color-preference/route.ts:45 |
| Generated package and Storybook assets | filesystem | packages/react/package.json:29 | packages/mcp/src/primer.ts:1 | packages/react/script/build:15, script/build-storybook:14 |

## 13. Configuration

| name | at |
| --- | --- |
| npm workspaces | package.json:4 |
| Node version | .nvmrc:1 |
| Build task prerequisites | turbo.json:5 |
| Core Storybook port | packages/react/package.json:42 |
| Styled Storybook port | packages/styled-react/package.json:27 |
| Preview deployment mode | script/build-docs:5 |
| Browser fixture URLs | e2e/test-helpers/storybook.ts:25 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | also_in | needs | from_docs | before | targets | note | surface | port | port_in | shell | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | npm, ci | ci | dichiarato | .github/workflows/ci.yml:138 | npm ci | Install locked dependencies for the npm workspaces. | not measured | yes | .github/workflows/ci.yml:180, .github/workflows/deploy_preview.yml:32 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | npm, install | project | dichiarato | script/setup:4 | npm install | Install npm workspace dependencies in the contributor checkout. | not measured | yes |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | npm, run, setup | project | dichiarato | contributor-docs/CONTRIBUTING.md:55 | npm run setup | Install workspace dependencies, build packages and install Playwright browser dependencies. | not measured | yes | package.json:12, script/setup:7, script/setup:10 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` | yes |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | npx, playwright, install, --with-deps | project | dichiarato | contributor-docs/testing.md:181 | npx playwright install --with-deps | Install browser binaries and system dependencies for Playwright. | not measured | yes |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` | yes | `[{"argv": ["npm", "install"], "declared_in": "script/setup:4", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares |  |  | . | node, script/setup-react-19.mts | ci | dichiarato | .github/workflows/ci.yml:140 | node script/setup-react-19.mts | Prepare the React 19 matrix variant after installation. | not measured | yes | .github/workflows/ci.yml:182, .github/workflows/ci.yml:214 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares | @primer/react |  | . | npm, install, @primer/react | project | dichiarato | README.md:34 | npm install @primer/react | Install the published React library from the root of a separate consumer app. | not measured |  |  | `{"tools": [{"name": "npm", "at": "README.md:34"}]}` | yes |  |  |  |  |  |  |  |  |  |
| prepares | @primer/react |  | . | yarn, add, @primer/react | project | dichiarato | README.md:38 | yarn add @primer/react | Install the published React library from the root of a separate consumer app. | not measured |  |  | `{"tools": [{"name": "Yarn", "at": "README.md:38"}]}` | yes |  |  |  |  |  |  |  |  |  |
| builds | primer |  | . | npm, run, build | project | dichiarato | package.json:13 | "build": "turbo run build --filter='!./examples/*'" | Build non-example workspaces with the Turbo dependency graph. | not measured |  | .github/workflows/ci.yml:142, script/setup:7 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` | @primer/react, @primer/styled-react, @primer/doc-gen, @primer/mcp, @primer/react-canvas |  |  |  |  |  |  |  |
| builds |  |  | . | npx, turbo, run, build | ci | dichiarato | .github/workflows/ci.yml:216 | npx turbo run build | Build all workspaces in the example CI job including the example applications. | not measured | yes |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  | The React 19 matrix branch runs its setup helper first. |  |  |  |  |  |  |
| builds | @primer/react |  | packages/react | npm, run, build | project | dichiarato | packages/react/package.json:39 | "build": "./script/build" | Build this workspace package. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/styled-react |  | packages/styled-react | npm, run, build | project | dichiarato | packages/styled-react/package.json:22 | "build": "script/build" | Build this workspace package. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/doc-gen |  | packages/doc-gen | npm, run, build | project | dichiarato | packages/doc-gen/package.json:24 | "build": "rolldown -c" | Build this workspace package. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/mcp |  | packages/mcp | npm, run, build | project | dichiarato | packages/mcp/package.json:34 | "build": "rolldown -c" | Build this workspace package. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/react-canvas |  | packages/canvas | npm, run, build | project | dichiarato | packages/canvas/package.json:20 | "build": "rolldown -c" | Build this workspace package. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares | primer |  | . | npm, run, build:components.json | project | dichiarato | package.json:23 | "build:components.json": "npm run build:components.json -w @primer/react" | Generate component metadata consumed by documentation and MCP. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares | @primer/react |  | packages/react | npm, run, build:components.json | project | dichiarato | packages/react/package.json:46 | "build:components.json": "tsx script/components-json/build.ts" | Generate component metadata consumed by documentation and MCP. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares | primer |  | . | npm, run, build:hooks.json | project | dichiarato | package.json:24 | "build:hooks.json": "npm run build:hooks.json -w @primer/react" | Generate metadata for React hooks. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| prepares | @primer/react |  | packages/react | npm, run, build:hooks.json | project | dichiarato | packages/react/package.json:47 | "build:hooks.json": "tsx script/hooks-json/build.ts" | Generate metadata for React hooks. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| starts | @primer/react | Storybook catalogues | . | npm, start | project | dichiarato | contributor-docs/CONTRIBUTING.md:62 | npm start | Start the documented local Storybook through the root concurrent script. | not measured |  | package.json:18 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web | 6006 | packages/react/package.json:42 |  |  |  |
| starts | @primer/react | Storybook catalogues | . | npm, run, start:storybook | project | dichiarato | package.json:19 | "start:storybook": "npm run start:storybook -w @primer/react" | Forward the root launch to the Primer React workspace. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web | 6006 | packages/react/package.json:42 |  |  |  |
| starts | @primer/react | Storybook catalogues | packages/react | npm, run, start:storybook | project | dichiarato | packages/react/package.json:42 | "start:storybook": "STORYBOOK=true storybook dev -p 6006 --no-open" | Start the CSS Modules component catalogue without automatically opening a browser. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web | 6006 | packages/react/package.json:42 |  |  |  |
| starts | @primer/styled-react | Storybook catalogues | packages/styled-react | npm, run, storybook:dev | project | dichiarato | packages/styled-react/package.json:27 | "storybook:dev": "storybook dev -p 6007" | Start the styled React component catalogue. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web | 6007 | packages/styled-react/package.json:27 |  |  |  |
| builds | @primer/react | Storybook catalogues | . | npm, run, build:storybook | project | dichiarato | package.json:20 | "build:storybook": "script/build-storybook" | Build a static core Storybook under docs/public. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/react | Storybook catalogues | . | npm, run, build:docs | project | dichiarato | package.json:21 | "build:docs": "NODE_OPTIONS=--openssl-legacy-provider script/build-docs" | Generate the production docs wrapper artifacts with the deployed Storybook base path. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  | yes |  |  |
| builds | @primer/react | Storybook catalogues | . | npm, run, build:docs:preview | project | dichiarato | package.json:22 | "build:docs:preview": "NODE_OPTIONS=--openssl-legacy-provider script/build-docs preview" | Generate the docs preview assets with the preview Storybook base path. | not measured |  | .github/workflows/deploy_preview.yml:34 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  | yes |  |  |
| builds | @primer/react | Storybook catalogues | packages/react | npm, run, build:storybook | project | dichiarato | packages/react/package.json:43 | "build:storybook": "storybook build" | Build this package's standalone static Storybook catalogue. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  |  |  |
| builds | @primer/styled-react | Storybook catalogues | packages/styled-react | npm, run, build:storybook | project | dichiarato | packages/styled-react/package.json:24 | "build:storybook": "storybook build" | Build this package's standalone static Storybook catalogue. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  |  |  |
| starts | codesandbox | Browser example apps | examples/codesandbox | npm, run, dev | project | dichiarato | examples/codesandbox/package.json:7 | "dev": "vite" | Start the Vite example in development mode. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  | web |  |  |  |  |  |
| builds | codesandbox | Browser example apps | examples/codesandbox | npm, run, build | project | dichiarato | examples/codesandbox/package.json:8 | "build": "tsc && vite build" | Build the Vite example from its workspace. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  |  |  |
| starts | codesandbox | Browser example apps | examples/codesandbox | npm, run, preview | project | dichiarato | examples/codesandbox/package.json:9 | "preview": "vite preview" | Serve the built Vite example. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "examples/codesandbox/package.json:8", "root": "examples/codesandbox"}]` |  |  | web |  |  |  |  |  |
| starts | example-nextjs | Browser example apps | examples/nextjs | npm, run, develop | project | dichiarato | examples/nextjs/package.json:8 | "develop": "next" | Start the Next.js example in development mode. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  | web |  |  |  |  |  |
| builds | example-nextjs | Browser example apps | examples/nextjs | npm, run, build | project | dichiarato | examples/nextjs/package.json:7 | "build": "next build" | Build the Next.js example from its workspace. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  |  |  |
| starts | example-nextjs | Browser example apps | examples/nextjs | npm, run, start | project | dichiarato | examples/nextjs/package.json:9 | "start": "next start" | Serve the built Next.js example. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "examples/nextjs/package.json:7", "root": "examples/nextjs"}]` |  |  | web |  |  |  |  |  |
| starts | example-theming | Browser example apps | examples/theming | npm, run, develop | project | dichiarato | examples/theming/package.json:8 | "develop": "next" | Start the Next.js example in development mode. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  | web | 3000 | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:21 |  |  |  |
| builds | example-theming | Browser example apps | examples/theming | npm, run, build | project | dichiarato | examples/theming/package.json:7 | "build": "next build" | Build the Next.js example from its workspace. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  |  |  |
| starts | example-theming | Browser example apps | examples/theming | npm, run, start | project | dichiarato | examples/theming/package.json:9 | "start": "next start" | Serve the built Next.js example. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "examples/theming/package.json:7", "root": "examples/theming"}]` |  |  | web | 3000 | examples/theming/src/app/components/ThemePreference/ThemePreference.tsx:21 |  |  |  |
| tests | primer |  | . | npm, test | project | dichiarato | contributor-docs/testing.md:122 | npm test | Run the Vitest workspace projects locally. The interactive runner watches for changes by default. | not measured |  | package.json:30 | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Playwright browsers", "at": "script/setup:10"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` | @primer/react, @primer/styled-react, @primer/doc-gen, @primer/mcp, postcss-preset-primer, @primer/react-compiler-check, @primer/vitest-config |  |  |  |  |  | Vitest |  |
| tests |  |  | . | npm, test, --, --retry=1, --reporter=default, --reporter=github-actions, --reporter=./packages/vitest-config/src/flaky-test-reporter.ts | ci | dichiarato | .github/workflows/ci.yml:147 | npm test -- --retry=1 | Run Vitest in the Playwright CI image and report retried tests. | not measured | yes |  | `{"tools": [{"name": "Playwright v1.64.1 Jammy container", "at": ".github/workflows/ci.yml:145"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  | The React 19 matrix branch runs its setup helper before build. |  |  |  |  | Vitest |  |
| tests | primer |  | . | npm, test, --, -u | project | dichiarato | contributor-docs/testing.md:124 | npm test -- -u | Update Vitest test snapshots. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Playwright browsers", "at": "script/setup:10"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  |  |  |  |  | Vitest |  |
| tests | primer |  | . | npm, run, test:classname-coverage | project | dichiarato | package.json:33 | "test:classname-coverage": "node script/check-classname-tests.mjs" | Check the expected className test coverage. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}]` |  |  |  |  |  |  | Primer classname check |  |
| tests | @primer/doc-gen |  | packages/doc-gen | npm, run, test | project | dichiarato | packages/doc-gen/package.json:27 | "test": "vitest --run" | Run this workspace's Vitest tests once. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  | Vitest |  |
| tests | @primer/mcp |  | packages/mcp | npm, run, test | project | dichiarato | packages/mcp/package.json:35 | "test": "vitest --run" | Run this workspace's Vitest tests once. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:138", "root": "."}, {"argv": ["npm", "run", "build"], "declared_in": "package.json:13", "root": "."}]` |  |  |  |  |  |  | Vitest |  |
| tests | primer | Storybook catalogues | . | script/test-e2e | project | dichiarato | contributor-docs/testing.md:155 | script/test-e2e | Run browser checks inside the documented Playwright image against running Storybook servers. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Bash", "at": "script/setup:1"}, {"name": "Docker", "at": "script/test-e2e:26"}, {"name": "jq", "at": "script/test-e2e:5"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}, {"name": "Styled React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web |  |  | yes | Playwright | ui |
| tests | primer | Storybook catalogues | . | npx, playwright, test, --grep, @vrt | project | dichiarato | contributor-docs/testing.md:211 | npx playwright test --grep @vrt | Run visual regression checks against the local Storybook fixture. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Playwright browsers", "at": "script/setup:10"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}, {"name": "Styled React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web |  |  |  | Playwright | ui |
| debug | primer | Storybook catalogues | . | npx, playwright, test, --debug | project | dichiarato | contributor-docs/testing.md:159 | npx playwright test --debug | Debug a local Playwright test interactively. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Playwright browsers", "at": "script/setup:10"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}, {"name": "Styled React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web |  |  |  | Playwright | ui |
| debug | primer | Storybook catalogues | . | npx, playwright, test, --headed | project | dichiarato | contributor-docs/testing.md:160 | npx playwright test --headed | Run Playwright tests with the browser visible. | not measured |  |  | `{"tools": [{"name": "Node.js contributor version", "at": ".nvmrc:1"}, {"name": "npm 11.16.0", "at": "package.json:123"}, {"name": "Playwright browsers", "at": "script/setup:10"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}, {"name": "Styled React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` | yes | `[{"argv": ["npm", "run", "setup"], "declared_in": "contributor-docs/CONTRIBUTING.md:55", "root": "."}]` |  |  | web |  |  |  | Playwright | ui |
| tests |  | Storybook catalogues | . | npx, playwright, test, --grep, @vrt, --shard=${{ matrix.shard }}/${{ strategy.job-total }} | ci | dichiarato | .github/workflows/vrt-reports.yml:59 | npx playwright test --grep @vrt | Run the sharded visual regression checks against CI's hosted Storybook assets. | not measured | yes |  | `{"tools": [{"name": "Playwright v1.64.1 Jammy container", "at": ".github/workflows/vrt-reports.yml:54"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}, {"name": "Styled React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/vrt-reports.yml:35", "root": "."}, {"argv": ["npx", "turbo", "run", "build:storybook", "--filter=@primer/react", "--filter=@primer/styled-react", "--", "--test"], "declared_in": ".github/workflows/vrt-reports.yml:37", "root": "."}]` |  |  | web | 6006 | packages/react/package.json:42 |  | Playwright | ui |
| tests |  | Storybook catalogues | . | npx, playwright, test, --grep, @aat, --shard=${{ matrix.shard }}/${{ strategy.job-total }} | ci | dichiarato | .github/workflows/aat-reports.yml:51 | npx playwright test --grep @aat | Run the sharded automated accessibility checks against CI's hosted Storybook assets. | not measured | yes |  | `{"tools": [{"name": "Playwright v1.64.1 Jammy container", "at": ".github/workflows/aat-reports.yml:46"}], "services": [{"name": "Primer React Storybook", "at": "e2e/test-helpers/storybook.ts:25"}]}` |  | `[{"argv": ["npm", "ci"], "declared_in": ".github/workflows/aat-reports.yml:35", "root": "."}, {"argv": ["npx", "turbo", "run", "build:storybook", "--filter=@primer/react", "--", "--test"], "declared_in": ".github/workflows/aat-reports.yml:37", "root": "."}]` |  |  | web | 6006 | packages/react/package.json:42 |  | Playwright | ui |
| starts | @primer/mcp |  | . | npx, @primer/mcp@latest | project | dichiarato | packages/mcp/README.md:25 | npx @primer/mcp@latest | Run the published Primer documentation companion as a stdio process from an MCP client. | not measured |  |  | `{"tools": [{"name": "Node.js 20 or newer", "at": "packages/mcp/README.md:11"}]}` | yes |  |  |  |  |  |  |  |  |  |
| starts | @primer/doc-gen |  | . | npx, doc-gen, validate, ./packages/react/src/Button | project | dichiarato | packages/doc-gen/README.md:18 | npx doc-gen validate | Runs the doc-gen binary to validate the docs.json of a component against its TypeScript props. | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| STORYBOOK | The development wrapper sets the Storybook mode flag. | @primer/react | no | no | starts | packages/react/package.json:42 |  |
| DEPLOY_ENV | Preview and production select a story glob that excludes development-only stories. | @primer/react | no | no | builds, starts | packages/react/.storybook/main.ts:12 | packages/react/.storybook/main.ts:12 |
| NODE_OPTIONS | Root docs wrappers enable the OpenSSL legacy provider for their Node child process. | primer | no | no | builds | package.json:21, package.json:22 |  |
| STORYBOOK_URL | Override the core Storybook base used in Playwright tests. The Docker wrapper supplies its own host mapping. | @primer/react, primer | no | no | tests, debug | script/test-e2e:14, e2e/test-helpers/storybook.ts:25 | e2e/test-helpers/storybook.ts:25 |
| STYLED_REACT_STORYBOOK_URL | Override the styled Storybook base used in browser tests. | @primer/styled-react, primer | no | no | tests, debug | script/test-e2e:20, e2e/test-helpers/storybook.ts:25 | e2e/test-helpers/storybook.ts:25 |
| CI | Playwright changes retries and focused-test handling on CI. | primer | no | no | tests | playwright.config.ts:19, playwright.config.ts:20 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Hosted Primer documentation | This checkout builds Storybook preview assets. The MCP companion obtains the public documentation text from primer.style. |

### Of the graph

| what | why |
| --- | --- |
| Consumer project integration | The case maps package entry points and checked-in fixtures. Consumer applications define their own app data and endpoints. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @primer/react | Standalone library application | Start Storybook or a checked-in consuming example to view the UI. | not_started |
| @primer/react | Full public documentation runtime | The docs wrappers here produce static Storybook artifacts. The public design system documentation lives on primer.style. | outside_repository |
| example-theming | Theme example account | The example persists a color preference cookie without an account. | no_login |
|  | Standalone format and type diagnostics. | Root and example manifests declare lint or type-check separately from the Vitest and Playwright runner commands. | other_kind |
| codesandbox | The example has no tests. | No test file under examples/codesandbox and no test script in its manifest. | no_tests |
| example-nextjs | The example has no tests. | No test file under examples/nextjs and no test script in its manifest. | no_tests |
| example-theming | The example has no tests. | No test file under examples/theming and no test script in its manifest. | no_tests |
