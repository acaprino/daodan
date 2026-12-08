# Radix Themes (`radix-themes`)

Written by `python tests/references/case_pages.py` from the references in `examples/radix-themes/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/radix-ui/themes |
| commit | 1faff10ac26ae17f09944d418c6949b93fc6b566 |
| licence | MIT |
| why | React component and CSS library with a Next.js playground that links the workspace package and renders component variants for a Playwright visual suite. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 7 |
| flows | 3 |
| flow steps | 7 |
| modules | 3 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 10 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof |
| --- | --- | --- | --- | --- | --- | --- |
| Radix Themes | altro |  |  | Pre-styled React component library, theme provider, and playground. | . | `[{"at": "apps/playground/app/layout.tsx:4", "has": "@radix-ui/themes/styles.css"}]` |
| Contributor | attore | external |  | Explores components or runs workspace tasks. |  | `[{"at": ".github/CONTRIBUTING.md:104", "has": "pnpm dev"}]` |
| Playground web app | applicazione |  | Radix Themes | Next.js app demonstrates local workspace component variants. | apps/playground/app | `[{"at": "apps/playground/app/layout.tsx:4", "has": "@radix-ui/themes/styles.css"}]` |
| Theme provider | funzionalità |  | Radix Themes | Provides an inherited theme context and renders attributes used by CSS. | packages/radix-ui-themes/src/components/theme.tsx | `[{"at": "packages/radix-ui-themes/src/components/theme.tsx:159", "has": "ThemeContext.Provider"}]` |
| Themed Button | schermata |  | Radix Themes | Renders the button variants under the standard Radix styling. | packages/radix-ui-themes/src/components/button.tsx, apps/playground/app/(themeable)/sink/button/page.tsx | `[{"at": "packages/radix-ui-themes/src/components/button.tsx:10", "has": "<BaseButton"}]` |
| Playwright visual suite | funzionalità |  | Radix Themes | Navigates into demo routes and checks screenshot snapshots. | apps/playground/tests/visual-regression.spec.ts, apps/playground/playwright.config.ts | `[{"at": "apps/playground/tests/visual-regression.spec.ts:270", "has": "toHaveScreenshot("}]` |
| Workspace package build | funzionalità |  | Radix Themes | Builds package JavaScript, definitions and CSS. | packages/radix-ui-themes/scripts, turbo.json | `[{"at": "packages/radix-ui-themes/package.json:80", "has": "pnpm build:js && pnpm build:css"}]` |

## 4. Flows

### Render themed button variants in the playground

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Contributor, Playground web app, Theme provider, Themed Button |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contributor | Opens a component demo in the playground. |

**Effects**

| node | what |
| --- | --- |
| Themed Button | Shows Button variants styled by Radix Themes. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Playground web app | Open the documented development playground | attiva | .github/CONTRIBUTING.md:107 | http://localhost:3000/sink |
| 2 | Playground web app | Theme provider | Wrap the component demos in the configured Theme | chiama | apps/playground/app/(themeable)/layout.tsx:5 | <Theme appearance="dark" accentColor="violet"> |
| 3 | Playground web app | Themed Button | Render a Button with selected size and variant | chiama | apps/playground/app/(themeable)/sink/button/page.tsx:34 | <Button size={size} variant={variant}> |
| 4 | Theme provider | Themed Button | Expose the active color through theme attributes | scrive | packages/radix-ui-themes/src/components/theme.tsx:197 | data-accent-color={accentColor} |

### Build workspace package artifacts

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Contributor, Workspace package build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Contributor | Invokes the workspace build. |

**Effects**

| node | what |
| --- | --- |
| Workspace package build | Generates the library's JavaScript and CSS artifacts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Workspace package build | Build the workspace in dependency order | attiva | package.json:7 | turbo run build |

### Compare the rendered button against snapshots

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Contributor, Playwright visual suite, Playground web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Contributor | Runs Playwright visual regression tests. |

**Effects**

| node | what |
| --- | --- |
| Playwright visual suite | Compares a component screenshot after opening the playground. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Playwright visual suite | Run the visual regression suite | attiva | .github/workflows/ci.yml:84 | pnpm test:vr |
| 2 | Playwright visual suite | Playground web app | Open the button demo route | attiva | apps/playground/tests/visual-regression.spec.ts:268 | page.goto('/sink/button') |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/playground | apps/playground/package.json |
| npm-package | packages/radix-ui-themes | packages/radix-ui-themes/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| monorepo | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml | typescript | pnpm, Turborepo | pnpm and Turborepo workspace root that builds, lints and tests the package and the playground. |
| playground | support | example |  | no | apps/playground | pnpm | apps/playground/package.json | pnpm-lock.yaml | typescript | Next.js, Playwright | Next.js playground that renders the Radix Themes components and their variants for development and the Playwright visual regression suite. |
| @radix-ui/themes | module | library |  | no | packages/radix-ui-themes | pnpm | packages/radix-ui-themes/package.json | pnpm-lock.yaml | typescript | React, esbuild, PostCSS | React component library with its CSS themes, tokens and layout utilities, built with esbuild and PostCSS. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | playground | @radix-ui/themes | apps/playground/package.json:17 | workspace-dependency |

## 8. External services and projects

None.

## 9. Entry points

### server

| name | module | at | port |
| --- | --- | --- | --- |
| Next.js dev server | playground | apps/playground/package.json:6 | 3000 |

### test

| name | module | at |
| --- | --- | --- |
| Button screenshot case | playground | apps/playground/tests/visual-regression.spec.ts:267 |

### pages

| module | path | at |
| --- | --- | --- |
| playground | /sink/button | apps/playground/app/(themeable)/sink/button/page.tsx:8 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| name | at |
| --- | --- |
| Build dependency ordering | turbo.json:6 |
| Playwright production server | apps/playground/playwright.config.ts:29 |
| Theme accent data attribute | packages/radix-ui-themes/src/components/theme.tsx:197 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | from_docs | surface | port | port_in | before | runner | scope | targets | interactive | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/actions/ci-setup/action.yml:19 | pnpm install --frozen-lockfile | Installs all workspace dependencies from the pinned lockfile. | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| starts |  | Playground web app | . | pnpm, dev | project | dichiarato | .github/CONTRIBUTING.md:104 | pnpm dev | Starts the playground and the workspace watch tasks through Turbo. | not measured | yes | yes | web | 3000 | .github/CONTRIBUTING.md:107 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/ci-setup/action.yml:19"}]` |  |  |  |  |  |
| builds |  |  | . | pnpm, build | project | dichiarato | .github/CONTRIBUTING.md:111 | pnpm build | Builds theme distributions and the Next.js playground in dependency order. | not measured | yes | yes |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/ci-setup/action.yml:19"}]` |  |  |  |  |  |
| builds | @radix-ui/themes |  | . | pnpm, --filter, @radix-ui/*, build | ci | dichiarato | .github/workflows/ci.yml:24 | pnpm --filter "@radix-ui/*" build | Builds the library's CommonJS, ESM, type declarations and CSS. | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/ci-setup/action.yml:19"}]` |  |  |  |  |  |
| builds | playground |  | apps/playground | pnpm, run, build | project | dichiarato | apps/playground/package.json:7 | next build | Builds the playground from its own package. | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "--filter", "@radix-ui/*", "build"], "declared_in": ".github/workflows/ci.yml:24"}]` |  |  |  |  |  |
| starts | playground | Playground web app | apps/playground | pnpm, run, start | project | dichiarato | apps/playground/package.json:8 | next start | Serves the production build of the playground. | not measured |  |  | web | 3000 | apps/playground/playwright.config.ts:15 | `[{"root": "apps/playground", "argv": ["pnpm", "run", "build"], "declared_in": "apps/playground/package.json:7"}]` |  |  |  |  |  |
| prepares | playground |  | . | pnpm, --filter, playground, exec, playwright, install, --with-deps | ci | dichiarato | .github/workflows/ci.yml:81 | pnpm --filter "playground" exec playwright install --with-deps | Installs Playwright browser binaries and native dependencies. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | playground | Playground web app | . | pnpm, test:vr | ci | dichiarato | .github/workflows/ci.yml:84 | pnpm test:vr | Runs visual snapshots against Playwright's production playground web server. | not measured |  |  | web | 3000 | apps/playground/playwright.config.ts:15 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/ci-setup/action.yml:19"}, {"root": ".", "argv": ["pnpm", "--filter", "@radix-ui/*", "build"], "declared_in": ".github/workflows/ci.yml:24"}, {"root": ".", "argv": ["pnpm", "--filter", "playground", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:81"}]` | Playwright | ui | @radix-ui/themes |  |  |
| tests | playground |  | apps/playground | pnpm, run, test:vr:ui | project | dichiarato | apps/playground/package.json:12 | playwright test --ui | Opens Playwright's interactive test interface for the playground. | not measured |  |  | web |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/ci-setup/action.yml:19"}, {"root": ".", "argv": ["pnpm", "--filter", "@radix-ui/*", "build"], "declared_in": ".github/workflows/ci.yml:24"}, {"root": ".", "argv": ["pnpm", "--filter", "playground", "exec", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/ci.yml:81"}]` | playwright | ui | @radix-ui/themes | yes |  |
| builds | @radix-ui/themes |  | packages/radix-ui-themes | pnpm, run, dev | project | dichiarato | packages/radix-ui-themes/package.json:87 | pnpm dev:js & pnpm dev:css | Watches library JavaScript and CSS builds without serving a web app. | not measured |  |  |  |  |  |  |  |  |  |  | Uses the workspace dependencies and shell job control. |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The component library is imported by a consumer. | A running playground is provided in a separate workspace. |

### Of the graph

| what | why |
| --- | --- |
| The component library is imported by a consumer. | A running playground is provided in a separate workspace. |

### Of the commands

| what | why | class |
| --- | --- | --- |
| Lint and formatting checks | The workspace defines separate lint and format checks. These are not visual regression tests. | other_kind |
