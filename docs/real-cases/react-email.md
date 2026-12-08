# React Email (`react-email`)

Written by `python tests/references/case_pages.py` from the references in `examples/react-email/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/resend/react-email |
| commit | 02cbb444c3a8ba1d338ea20ad82fdfada0852b46 |
| licence | MIT |
| why | React email component and renderer workspace. The email CLI previews and exports local templates, while the repository provides a website, documentation and example preview packages. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 7 |
| flows | 3 |
| flow steps | 6 |
| modules | 14 |
| entry points | 6 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 25 |
| proposed commands | 1 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof |
| --- | --- | --- | --- | --- | --- | --- |
| React Email | altro |  |  | Components, CLI, preview server, and renderers for building emails in React. | . | `[{"at": "packages/react-email/src/cli/index.ts:69", "has": ".command('dev')"}]` |
| Template developer | attore | external |  | Develops a template, previews it in a browser or exports HTML. |  | `[{"at": "apps/demo/package.json:7", "has": "email-dev dev"}]` |
| Email CLI | applicazione |  | React Email | Implements dev, build, start and export command dispatch. | packages/react-email/src/cli | `[{"at": "packages/react-email/src/cli/index.ts:69", "has": ".command('dev')"}]` |
| Template preview server | applicazione |  | React Email | Runs the hot-reloading local preview server for email templates. | apps/demo, playground | `[{"at": "packages/react-email/src/cli/commands/dev.ts:31", "has": "setupHotreloading("}]` |
| HTML renderer | funzionalità |  | React Email | Renders React elements through streamed react-dom output and converts the resulting markup. | packages/render | `[{"at": "packages/render/src/node/render.tsx:49", "has": "renderToPipeableStream"}]` |
| Local templates and output | filesystem |  | React Email | Local input components and rendered output files. | apps/demo/emails | `[{"at": "packages/react-email/src/cli/commands/export.ts:131", "has": "writeFileSync(htmlPath, rendered)"}]` |
| Workspace tests | funzionalità |  | React Email | Runs the workspace test suite and browser-backed integration checks. | .github/workflows | `[{"at": ".github/workflows/tests.yml:44", "has": "pnpm test"}]` |

## 4. Flows

### Preview templates on a local server

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Template developer, Email CLI, Template preview server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Template developer | Runs the demo package's dev command. |

**Effects**

| node | what |
| --- | --- |
| Template preview server | Starts the preview server with live template reload. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Template developer | Email CLI | Call the CLI through the demo wrapper | attiva | apps/demo/package.json:7 | email-dev dev |
| 2 | Email CLI | Template preview server | Start the preview for the selected template directory | attiva | packages/react-email/src/cli/commands/dev.ts:23 | startDevServer( |

### Export a template to a local HTML file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Template developer, Email CLI, HTML renderer, Local templates and output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Template developer | Invokes the local template export command. |

**Effects**

| node | what |
| --- | --- |
| Local templates and output | Writes the rendered HTML artifact. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Template developer | Email CLI | Dispatch the export subcommand | attiva | packages/react-email/src/cli/index.ts:112 | .command('export') |
| 2 | Email CLI | HTML renderer | Bundle the template with the renderer utility exports | chiama | packages/react-email/src/cli/commands/export.ts:248 | renderingUtilitiesExporter(batch) |
| 3 | HTML renderer | Local templates and output | Write the rendered template into the export output | scrive | packages/react-email/src/cli/commands/export.ts:131 | writeFileSync(htmlPath, rendered) |

### Build and test the workspace

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Template developer, Workspace tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Template developer | Runs CI for the pinned workspace. |

**Effects**

| node | what |
| --- | --- |
| Workspace tests | Validates package builds and test suites. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Template developer | Workspace tests | Run the workspace test orchestrator | attiva | .github/workflows/tests.yml:44 | pnpm test |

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
| npm-package | apps/demo | apps/demo/package.json |
| npm-package | apps/docs | apps/docs/package.json |
| npm-package | apps/web | apps/web/package.json |
| npm-package | benchmarks/tailwind | benchmarks/tailwind/package.json |
| npm-package | benchmarks/ui | benchmarks/ui/package.json |
| npm-package | packages/create-email | packages/create-email/package.json |
| npm-package | packages/editor | packages/editor/package.json |
| npm-package | packages/react-email | packages/react-email/package.json |
| npm-package | packages/render | packages/render/package.json |
| npm-package | packages/tsconfig | packages/tsconfig/package.json |
| npm-package | packages/ui | packages/ui/package.json |
| npm-package | packages/react-email/dev | packages/react-email/dev/package.json |
| npm-package | playground | playground/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| react-email-monorepo | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml | typescript | pnpm, Turborepo, Vitest, Playwright, React, Next.js | Root of the pnpm and Turborepo workspace: shared scripts for build, test, lint and release. |
| demo | support | example |  | no | apps/demo | pnpm | apps/demo/package.json | pnpm-lock.yaml | typescript, javascript | React Email demo | Preview app of the checked-in example email templates, served by the email CLI run from source. |
| docs | support | docs |  | no | apps/docs | pnpm | apps/docs/package.json | pnpm-lock.yaml | typescript, javascript | Mintlify | The Mintlify documentation site of React Email. |
| web | module | app | web | yes | apps/web | pnpm | apps/web/package.json | pnpm-lock.yaml | typescript, javascript | Next.js | The react.email website, a Next.js app with the component gallery and editor examples. |
| @benchmarks/tailwind-component | support | benchmark |  | no | benchmarks/tailwind | pnpm | benchmarks/tailwind/package.json | pnpm-lock.yaml | typescript, javascript | Tailwind CSS | tinybench benchmarks that measure the rendering cost of the Tailwind component. |
| @benchmarks/ui | support | benchmark |  | no | benchmarks/ui | pnpm | benchmarks/ui/package.json | pnpm-lock.yaml | typescript, javascript | React | tinybench benchmarks that time email previews served by the preview server. |
| create-email | module | cli |  | yes | packages/create-email | pnpm | packages/create-email/package.json | pnpm-lock.yaml | typescript, javascript | Node.js | Command line that scaffolds a new React Email project from a template. |
| @react-email/editor | module | library |  | no | packages/editor | pnpm | packages/editor/package.json | pnpm-lock.yaml | typescript, javascript | React editor | A rich text editor for editing and building email templates. |
| react-email | module | cli |  | yes | packages/react-email | pnpm | packages/react-email/package.json | pnpm-lock.yaml | typescript, javascript | React Email CLI | The email command line (dev, build, start, export of a live preview of email templates) and the React Email components. |
| @react-email/render | module | library |  | no | packages/render | pnpm | packages/render/package.json | pnpm-lock.yaml | typescript, javascript | React DOM streaming | Transforms React components into HTML email templates. |
| tsconfig | support | config |  | no | packages/tsconfig | pnpm | packages/tsconfig/package.json | pnpm-lock.yaml | typescript, javascript | TypeScript config | Shared TypeScript configuration files of the workspace. |
| @react-email/ui | module | app | web | yes | packages/ui | pnpm | packages/ui/package.json | pnpm-lock.yaml | typescript, javascript | React | The Next.js preview app that shows email templates live in the browser. |
| email-dev | support | tooling |  | no | packages/react-email/dev | pnpm | packages/react-email/dev/package.json | pnpm-lock.yaml | typescript, javascript | tsx | Private wrapper that runs the email command line from its TypeScript source with tsx. |
| playground | support | example |  | no | playground | pnpm | playground/package.json | pnpm-lock.yaml | typescript, javascript | React Email preview | Playground to experiment with the components from source in the live preview. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | demo | react-email | apps/demo/package.json | workspace-dependency |
| dependency | demo | email-dev | apps/demo/package.json | workspace-dependency |
| dependency | demo | tsconfig | apps/demo/package.json | workspace-dependency |
| dependency | demo | @react-email/ui | apps/demo/package.json | workspace-dependency |
| dependency | web | @react-email/editor | apps/web/package.json | workspace-dependency |
| dependency | web | @react-email/render | apps/web/package.json | workspace-dependency |
| dependency | web | email-dev | apps/web/package.json | workspace-dependency |
| dependency | web | react-email | apps/web/package.json | workspace-dependency |
| dependency | web | @react-email/ui | apps/web/package.json | workspace-dependency |
| dependency | web | tsconfig | apps/web/package.json | workspace-dependency |
| dependency | @benchmarks/tailwind-component | @react-email/render | benchmarks/tailwind/package.json | workspace-dependency |
| dependency | @benchmarks/tailwind-component | react-email | benchmarks/tailwind/package.json | workspace-dependency |
| dependency | @benchmarks/tailwind-component | tsconfig | benchmarks/tailwind/package.json | workspace-dependency |
| dependency | @benchmarks/ui | react-email | benchmarks/ui/package.json | workspace-dependency |
| dependency | @benchmarks/ui | tsconfig | benchmarks/ui/package.json | workspace-dependency |
| dependency | create-email | tsconfig | packages/create-email/package.json | workspace-dependency |
| dependency | @react-email/editor | react-email | packages/editor/package.json | workspace-dependency |
| dependency | @react-email/editor | tsconfig | packages/editor/package.json | workspace-dependency |
| dependency | react-email | @react-email/render | packages/react-email/package.json | workspace-dependency |
| dependency | @react-email/render | tsconfig | packages/render/package.json | workspace-dependency |
| dependency | @react-email/ui | react-email | packages/ui/package.json | workspace-dependency |
| dependency | playground | react-email | playground/package.json | workspace-dependency |
| dependency | playground | email-dev | playground/package.json | workspace-dependency |
| dependency | playground | @react-email/ui | playground/package.json | workspace-dependency |
| dependency | playground | tsconfig | playground/package.json | workspace-dependency |
| dependency | react-email-monorepo | tsconfig | package.json | workspace-dependency |

## 8. External services and projects

None.

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Published email command | react-email | packages/react-email/src/cli/index.ts:69 |
| Source development CLI wrapper | email-dev | packages/react-email/dev/index.js:12 |

### server

| name | module | at | port |
| --- | --- | --- | --- |
| Email preview development server | react-email | packages/react-email/src/cli/commands/dev.ts:23 | 3000 |

### test

| name | module | at |
| --- | --- | --- |
| Node stream render tests | @react-email/render | packages/render/src/node/render-node.spec.tsx |
| Tailwind and render browser integration | react-email | .github/workflows/e2e.yml:46 |
| Tailwind and render browser integration | @react-email/render | .github/workflows/e2e.yml:46 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| name | at |
| --- | --- |
| Default preview HTTP port | packages/react-email/src/cli/index.ts:76 |
| Browser for CI integration tests | .github/workflows/e2e.yml:36 |
| CI Redis URL is a runner setting | .github/workflows/tests.yml:47 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | before | needs | runner | scope | targets | surface | port | port_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | pnpm, install, --frozen-lockfile, --prefer-offline | ci | dichiarato | .github/workflows/tests.yml:34 | pnpm install --frozen-lockfile --prefer-offline | Installs the pinned monorepo dependencies. | not measured | yes |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/tests.yml:36 | pnpm build | Builds workspace packages and apps in Turbo dependency order. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}]` | `{"env": [{"name": "REDIS_URL"}]}` |  |  |  |  |  |  |  |
| tests |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/tests.yml:44 | pnpm test | Runs the workspace test scripts through Turbo. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  | Vitest | unit |  |  |  |  |  |
| tests |  |  | . | pnpm, vitest, run, scripts/release.spec.mts, scripts/publish-tarballs.spec.mts | ci | dichiarato | .github/workflows/tests.yml:55 | pnpm vitest run scripts/release.spec.mts | Runs the release helper's unit tests separately from the workspaces. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}]` |  | Vitest | unit | react-email-monorepo |  |  |  |  |
| prepares |  |  | . | pnpm, exec, playwright, install, chromium, --with-deps | ci | dichiarato | .github/workflows/e2e.yml:36 | pnpm exec playwright install chromium --with-deps | Installs Chromium and system dependencies for integration tests. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/e2e.yml:34"}]` |  |  |  |  |  |  |  |  |
| tests |  |  | . | pnpm, turbo, test:e2e | ci | dichiarato | .github/workflows/e2e.yml:46 | pnpm turbo test:e2e | Runs browser-driven integration tests for Tailwind and rendering. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/e2e.yml:34"}, {"root": ".", "argv": ["pnpm", "exec", "playwright", "install", "chromium", "--with-deps"], "declared_in": ".github/workflows/e2e.yml:36"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/e2e.yml:38"}]` |  | Vitest and Playwright | integration | react-email, @react-email/render |  |  |  |  |
| starts | demo | Template preview server | apps/demo | pnpm, dev | project | dichiarato | apps/demo/package.json:7 | email-dev dev | Starts the checked-in template demo with live reload. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  |  |  |  | web | 3000 | packages/react-email/src/cli/index.ts:76 | Build the workspace dependencies first. The email-dev wrapper runs the TypeScript CLI, which resolves locally built workspace exports. |
| builds | demo |  | apps/demo | pnpm, build | project | dichiarato | apps/demo/package.json:6 | email-dev build | Builds the production demo preview. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  |  |  |  |  |  |  | Build the workspace dependencies first. The email-dev wrapper runs the TypeScript CLI, which resolves locally built workspace exports. |
| starts | demo | Template preview server | apps/demo | pnpm, start | project | dichiarato | apps/demo/package.json:8 | email-dev start | Serves the built demo preview. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": "apps/demo", "argv": ["pnpm", "build"], "declared_in": "apps/demo/package.json:6"}]` |  |  |  |  | web |  |  |  |
| builds | demo |  | apps/demo | pnpm, export | project | dichiarato | apps/demo/package.json:9 | email-dev export | Exports demo templates into generated files. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  |  |  |  |  |  |  | Build the workspace dependencies first. The email-dev wrapper runs the TypeScript CLI, which resolves locally built workspace exports. |
| starts | playground | Template preview server | playground | pnpm, dev | project | dichiarato | playground/package.json:7 | email-dev dev | Starts the isolated playground preview. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  |  |  |  | web | 3000 | packages/react-email/src/cli/index.ts:76 | Build the workspace dependencies first. The email-dev wrapper runs the TypeScript CLI, which resolves locally built workspace exports. |
| builds | playground |  | playground | pnpm, export | project | dichiarato | playground/package.json:8 | email-dev export | Exports the playground's local templates into files. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` |  |  |  |  |  |  |  | Build the workspace dependencies first. The email-dev wrapper runs the TypeScript CLI, which resolves locally built workspace exports. |
| starts | web |  | apps/web | pnpm, dev | project | dichiarato | apps/web/package.json:6 | next dev | Starts the React Email website developer server. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` | `{"env": [{"name": "REDIS_URL"}]}` |  |  |  | web |  |  | Build the workspace dependencies first. The web API also expects REDIS_URL. |
| builds | web |  | apps/web | pnpm, build | project | dichiarato | apps/web/package.json:7 | next build | Builds the Next.js website. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/tests.yml:36"}]` | `{"env": [{"name": "REDIS_URL"}]}` |  |  |  |  |  |  | Build the workspace dependencies first. The web API also expects REDIS_URL. |
| starts | docs |  | apps/docs | pnpm, dev | project | dichiarato | apps/docs/package.json:6 | npx mint@4.2.1158 dev | Starts the independent Mintlify documentation development server. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}]` |  |  |  |  | web |  |  |  |
| tests | @react-email/render |  | packages/render | pnpm, test | project | dichiarato | packages/render/package.json:101 | vitest run | Runs the renderer package's tests once. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile", "--prefer-offline"], "declared_in": ".github/workflows/tests.yml:34"}]` |  | Vitest | unit |  |  |  |  |  |
| tests | web |  | apps/web | pnpm, test | project | dichiarato | apps/web/package.json:11 | vitest run --bail 1 | Runs the website's Vitest tests once. | not measured |  |  |  | vitest | unit |  |  |  |  |  |
| tests | create-email |  | packages/create-email | pnpm, test | project | dichiarato | packages/create-email/package.json:16 | vitest run | Runs the scaffolder's Vitest tests once. | not measured |  |  |  | vitest | unit |  |  |  |  |  |
| tests | @react-email/editor |  | packages/editor | pnpm, test | project | dichiarato | packages/editor/package.json:84 | vitest run | Runs the editor's Vitest projects (unit and browser) once. | not measured |  |  |  | vitest | unit |  |  |  |  |  |
| tests | react-email |  | packages/react-email | pnpm, test | project | dichiarato | packages/react-email/package.json:18 | vitest run | Runs the Vitest tests of the CLI and the components once. | not measured |  |  |  | vitest | unit |  |  |  |  |  |
| starts | email-dev |  | packages/react-email/dev | pnpm, start | project | dichiarato | packages/react-email/dev/package.json:8 | node . | Runs the email command line from its TypeScript source (../src/cli/index.ts) through tsx. | not measured |  |  |  |  |  | react-email |  |  |  |  |
| starts | @react-email/ui |  | packages/ui | pnpm, dev | project | dichiarato | packages/ui/package.json:9 | tsx ./scripts/dev.mts | Starts the Next.js development server of the preview app alone, without the CLI. | not measured |  |  |  |  |  |  | web |  |  |  |
| tests | @react-email/ui |  | packages/ui | pnpm, test | project | dichiarato | packages/ui/package.json:11 | vitest run | Runs the preview app's Vitest tests once. | not measured |  |  |  | vitest | unit |  |  |  |  |  |
| starts | @benchmarks/tailwind-component |  | benchmarks/tailwind | pnpm, with-vs-without | project | dichiarato | benchmarks/tailwind/package.json:7 | tsx ./src/benchmark-with-vs-without | Runs the benchmark of rendering with and without the Tailwind component. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | @benchmarks/ui |  | benchmarks/ui | pnpm, email-previews | project | dichiarato | benchmarks/ui/package.json:7 | tsx ./src/email-previews.ts | Runs the benchmark of hot email previews against a preview server it starts. | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | create-email | packages/create-email | node, src/index.js | proposal | proposto | Runs the create-email command line from source. | No script starts it; its bin is the plain JavaScript file src/index.js, which Node runs from source. | packages/create-email/package.json:36 | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REDIS_URL | Configures Redis for the website test-send API rate limiter. The web module rejects an unset value. CI supplies its own endpoint. | no | yes | apps/web/src/lib/rate-limiter.ts:6 |  | web | builds, starts | `[{"where": "ci", "how": "literal", "at": ".github/workflows/tests.yml:38"}, {"where": "ci", "how": "literal", "at": ".github/workflows/e2e.yml:40"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Deployment and mail delivery are outside the template development path. | The recorded local CLI previews and exports templates. The examples directory contains independent consumers outside the workspace. |

### Of the graph

| what | why |
| --- | --- |
| Deployment and mail delivery are outside the template development path. | The recorded local CLI previews and exports templates. The examples directory contains independent consumers outside the workspace. |

### Of the commands

| what | why | class |
| --- | --- | --- |
| Independent mail provider examples | These examples are tracked but outside the pnpm workspace globs and require separate provider setup. | other_kind |
