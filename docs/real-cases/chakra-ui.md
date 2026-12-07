# Chakra UI (`chakra-ui`)

Written by `python tests/references/case_pages.py` from the references in `examples/chakra-ui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/chakra-ui/chakra-ui |
| commit | d8d067df7c3796f7570f201e2056dfa813dafd0a |
| licence | MIT |
| why | pnpm monorepo of the Chakra UI React component library (styled system on Emotion, default theme, charts, Panda preset), its CLI and codemod, a Next.js documentation site whose JSON API feeds the CLI and an Express/stdio MCP server, a Storybook and twelve framework sandboxes: the case proves a library-first system with many runnable interfaces, cross-module HTTP calls to a deployed docs site, committed generated registries and changesets releases. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 84 |
| flows | 28 |
| flow steps | 116 |
| modules | 21 |
| entry points | 98 |
| routes joined to callers | 15 |
| external calls | 17 |
| stores | 9 |
| declared commands | 85 |
| proposed commands | 8 |
| environment variables | 20 |
| of which secret | 7 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chakra UI | altro |  |  |  | The Chakra UI monorepo: an accessible React component library with its styled system and default theme, charts, a Panda CSS preset, a CLI, a codemod, the documentation site, an MCP server, a Storybook, framework sandboxes and the build and release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"chakra-ui\""}, {"at": "pnpm-workspace.yaml:2", "has": "packages/**"}]` |  |  |  |  |  |  |
| Component library | altro |  | Chakra UI |  | The published @chakra-ui/react package: React components built on Ark UI, a CSS-in-JS styled system on Emotion, the default theme and hooks. | packages/react | `[{"at": "packages/react/package.json:2", "has": "\"name\": \"@chakra-ui/react\""}, {"at": "packages/react/package.json:4", "has": "Responsive and accessible React UI components"}]` |  |  |  |  |  |  |
| Styled system | funzionalità |  | Component library |  | The engine that turns a theme configuration into a system: token dictionary, conditions, recipes, the chakra factory and the provider; it serializes styles and inserts them through Emotion. Holds the committed generated typings. | packages/react/src/styled-system | `[{"at": "packages/react/src/styled-system/system.ts:35", "has": "export function createSystem"}, {"at": "packages/react/src/styled-system/factory.tsx:329", "has": "export const chakra = chakraImpl"}]` |  |  |  |  |  |  |
| Default theme | funzionalità |  | Component library |  | The default tokens, semantic tokens, recipes, slot recipes, text and layer styles, and the default system built from them. | packages/react/src/theme, packages/react/src/preset.ts, packages/react/src/preset-base.ts | `[{"at": "packages/react/src/theme/index.ts:60", "has": "export const defaultThemeConfig"}, {"at": "packages/react/src/preset.ts:7", "has": "export const defaultSystem = createSystem(defaultConfig)"}]` |  |  |  |  |  |  |
| Components | funzionalità |  | Component library |  | About 120 component folders (button, dialog, menu, table, toast, ...) that read their recipe from the system context. | packages/react/src/components, packages/react/src/index.ts | `[{"at": "packages/react/src/components/button/button.tsx:16", "has": "createRecipeContext("}, {"at": "packages/react/src/index.ts:2", "has": "export * from \"./components\""}]` |  |  |  |  |  |  |
| Hooks | funzionalità |  | Component library |  | Public React hooks: breakpoints, media queries, disclosure, controllable state, overlays, hotkeys. | packages/react/src/hooks | `[{"at": "packages/react/src/index.ts:4", "has": "export * from \"./hooks\""}]` |  |  |  |  |  |  |
| Library tests | altro |  | Component library |  | Vitest unit tests and benchmarks of the styled system, tokens and hooks, run in jsdom by the root Vitest configuration. | packages/react/__tests__ | `[{"at": "packages/react/__tests__/system.test.ts:3", "has": "describe(\"system\""}]` |  |  |  |  |  |  |
| Charts | altro |  | Chakra UI |  | The published @chakra-ui/charts package: chart, bar list and bar segment components on Recharts, coloured from the Chakra system tokens. | packages/charts | `[{"at": "packages/charts/package.json:2", "has": "\"name\": \"@chakra-ui/charts\""}, {"at": "packages/charts/src/chart/index.ts:16", "has": "export * as Chart from \"./namespace\""}]` |  |  |  |  |  |  |
| Panda preset | altro |  | Chakra UI |  | The published @chakra-ui/panda-preset package: the Chakra theme ejected by the CLI and adapted for Panda CSS. | packages/panda-preset | `[{"at": "packages/panda-preset/package.json:2", "has": "\"name\": \"@chakra-ui/panda-preset\""}, {"at": "packages/panda-preset/package.json:35", "has": "chakra eject --outdir=src"}]` |  |  |  |  |  |  |
| CLI | altro |  | Chakra UI |  | The published @chakra-ui/cli (bin chakra): theme typings generation, snippets, Pro blocks, theme ejection and documentation lookups. | packages/cli | `[{"at": "packages/cli/src/index.ts:24", "has": "The official CLI for Chakra UI projects"}, {"at": "packages/cli/package.json:37", "has": "\"chakra\": \"bin/index.js\""}]` |  |  |  |  |  |  |
| Typegen command | funzionalità |  | CLI |  | Bundles a theme file with esbuild, loads the system it exports and writes TypeScript typings for tokens, recipes, conditions and props. | packages/cli/src/commands/typegen.ts, packages/cli/src/utils/io.ts, packages/cli/src/utils/generate-conditions.ts, packages/cli/src/utils/generate-prop-types.ts, packages/cli/src/utils/generate-recipe.ts, packages/cli/src/utils/generate-system-types.ts, packages/cli/src/utils/generate-tokens.ts | `[{"at": "packages/cli/src/commands/typegen.ts:41", "has": "new Command(\"typegen\")"}, {"at": "packages/cli/src/utils/io.ts:34", "has": "const result = await build({"}]` |  |  |  |  |  |  |
| Snippet command | funzionalità |  | CLI |  | Lists and adds composition snippets (provider, color mode, toaster, ...) to a project, with their snippet dependencies. | packages/cli/src/commands/snippet.ts | `[{"at": "packages/cli/src/commands/snippet.ts:27", "has": "new Command(\"snippet\")"}]` |  |  |  |  |  |  |
| Blocks command | funzionalità |  | CLI |  | Lists and adds Chakra UI Pro blocks; adding needs a Pro API key. | packages/cli/src/commands/blocks.ts | `[{"at": "packages/cli/src/commands/blocks.ts:52", "has": "new Command(\"blocks\")"}, {"at": "packages/cli/src/commands/blocks.ts:45", "has": "CHAKRA_UI_PRO_API_KEY environment variable is required"}]` |  |  |  |  |  |  |
| Docs lookup commands | funzionalità |  | CLI |  | component list/props/example, docs search and theme: print data served by the documentation site's API. | packages/cli/src/commands/component.ts, packages/cli/src/commands/docs.ts, packages/cli/src/commands/theme.ts | `[{"at": "packages/cli/src/commands/component.ts:13", "has": "new Command(\"component\")"}, {"at": "packages/cli/src/commands/docs.ts:9", "has": "new Command(\"docs\")"}]` |  |  |  |  |  |  |
| Eject command | funzionalità |  | CLI |  | Writes the default theme (tokens, recipes, styles) as editable source files. | packages/cli/src/commands/eject.ts | `[{"at": "packages/cli/src/commands/eject.ts:23", "has": "new Command(\"eject\")"}]` |  |  |  |  |  |  |
| Registry client | funzionalità |  | CLI |  | HTTP client of the CLI: compositions from REGISTRY_URL, types, examples, theme and search from CHAKRA_DOCS_URL, blocks from the Pro API, optionally through HTTPS_PROXY. | packages/cli/src/utils/fetch.ts, packages/cli/src/utils/schema.ts | `[{"at": "packages/cli/src/utils/fetch.ts:44", "has": "function request(input: string"}, {"at": "packages/cli/src/utils/schema.ts:34", "has": "REGISTRY_URL: z.string().default("}]` |  |  |  |  |  |  |
| Codemod | altro |  | Chakra UI |  | The published @chakra-ui/codemod (bin chakra-codemod): migrates a Chakra UI v2 code base to v3 with ts-morph transforms. | packages/codemod | `[{"at": "packages/codemod/package.json:2", "has": "\"name\": \"@chakra-ui/codemod\""}, {"at": "packages/codemod/package.json:37", "has": "\"chakra-codemod\": \"bin/index.js\""}]` |  |  |  |  |  |  |
| Upgrade command | funzionalità |  | Codemod |  | Checks the git tree, swaps packages with the project's package manager, runs every upgrade transform, optionally adds snippets and writes a report. | packages/codemod/src/upgrade.ts, packages/codemod/src/index.ts, packages/codemod/src/utils | `[{"at": "packages/codemod/src/index.ts:22", "has": ".command(\"upgrade [revision]\")"}, {"at": "packages/codemod/src/upgrade.ts:35", "has": "export async function upgrade("}]` |  |  |  |  |  |  |
| Transforms | funzionalità |  | Codemod |  | Per-component, prop, theme and type transforms applied to the project's source files. | packages/codemod/src/transforms, packages/codemod/src/transforms.ts, packages/codemod/src/run-transform.ts, packages/codemod/src/transform.ts | `[{"at": "packages/codemod/src/transforms.ts:34", "has": "export const transforms"}, {"at": "packages/codemod/src/run-transform.ts:93", "has": "const project = new Project({"}]` |  |  |  |  |  |  |
| Codemod tests | altro |  | Codemod |  | Vitest tests of every transform in a node environment. | packages/codemod/__tests__, packages/codemod/vitest.config.ts | `[{"at": "packages/codemod/vitest.config.ts:5", "has": "environment: \"node\""}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Chakra UI | Browser, Vercel | The Next.js site chakra-ui.com: documentation, blog, guides, showcase, playground, a JSON API of types, examples and theme, and llms.txt exports. | apps/www | `[{"at": "apps/www/package.json:2", "has": "\"name\": \"@chakra-ui/www\""}, {"at": "apps/www/package.json:6", "has": "\"dev\": \"next dev\""}]` |  |  |  |  |  |  |
| Home page | schermata |  | Documentation site | Browser | The landing page with hero, features, community statistics, sponsors and testimonials. | apps/www/app/page.tsx, apps/www/components/site | `[{"at": "apps/www/app/page.tsx:47", "has": "export default function Page()"}]` |  |  |  |  |  |  |
| Community statistics | funzionalità |  | Home page |  | Server-side fetches of GitHub stars, monthly npm downloads, Discord members and Open Collective sponsors, with fixed fallbacks. | apps/www/lib/get-github-stars.ts, apps/www/lib/get-npm-downloads.ts, apps/www/lib/get-discord-members.ts, apps/www/lib/get-sponsors.ts | `[{"at": "apps/www/lib/get-npm-downloads.ts:3", "has": "export async function getNpmDownloads()"}, {"at": "apps/www/components/site/stat.section.tsx:82", "has": "getGithubStars()"}]` |  |  |  |  |  |  |
| Documentation pages | schermata |  | Documentation site | Browser | One page per MDX document under /docs, with live examples loaded from the compositions. | apps/www/app/docs, apps/www/components/mdx, apps/www/components/example.tsx | `[{"at": "apps/www/app/docs/[...slug]/page.tsx:20", "has": "export default async function Page"}, {"at": "apps/www/app/docs/[...slug]/page.tsx:14", "has": "import { docs } from \".velite\""}]` |  |  |  |  |  |  |
| StackBlitz export | funzionalità |  | Documentation pages |  | The button that opens an example as a Vite project on StackBlitz. | apps/www/lib/stackblitz.ts, apps/www/components/stackblitz-button.tsx | `[{"at": "apps/www/lib/stackblitz.ts:189", "has": "export async function openInStackblitzReact"}]` |  |  |  |  |  |  |
| Blog | schermata |  | Documentation site | Browser | Blog index and posts. | apps/www/app/blog | `[{"at": "apps/www/app/blog/page.tsx:8", "has": "title: \"Blog\""}]` |  |  |  |  |  |  |
| Guides | schermata |  | Documentation site | Browser | Guide index and guide pages. | apps/www/app/guides | `[{"at": "apps/www/app/guides/page.tsx:26", "has": "title: \"Guides\""}]` |  |  |  |  |  |  |
| Showcase | schermata |  | Documentation site | Browser | Gallery of sites built with Chakra UI. | apps/www/app/showcase | `[{"at": "apps/www/app/showcase/page.tsx:20", "has": "title: \"Showcase\""}]` |  |  |  |  |  |  |
| Shipped | schermata |  | Documentation site | Browser | Stories of products shipped with Chakra. | apps/www/app/shipped | `[{"at": "apps/www/app/shipped/page.tsx:26", "has": "title: \"Shipped\""}]` |  |  |  |  |  |  |
| Playground | schermata |  | Documentation site | Browser | A page that renders many compositions together. | apps/www/app/playground | `[{"at": "apps/www/app/playground/page.tsx:35", "has": "title: \"Playground\""}]` |  |  |  |  |  |  |
| Launch week | schermata |  | Documentation site | Browser | The launch week announcement page. | apps/www/app/launch-week | `[{"at": "apps/www/app/launch-week/page.tsx:283", "has": "export default function LaunchWeekPage()"}]` |  |  |  |  |  |  |
| Props | schermata |  | Documentation site | Browser | A bare page showing the prop table of the badge component. | apps/www/app/props | `[{"at": "apps/www/app/props/page.tsx:8", "has": "<PropTable component=\"badge\" />"}]` |  |  |  |  |  |  |
| Docs data API | servizio o API |  | Documentation site | Vercel | JSON routes with CORS that serve component types, examples, theme specification and a fuzzy search, read from the committed registry files. | apps/www/app/api, apps/www/middleware.ts, apps/www/lib/read-public-file.ts, apps/www/lib/search.ts | `[{"at": "apps/www/app/api/types/route.ts:5", "has": "export async function GET()"}, {"at": "apps/www/middleware.ts:27", "has": "matcher: \"/api/:path*\""}]` | GET /api/types, GET /api/types/[component], GET /api/theme, GET /api/theme/[...slug], GET /api/example/[id], GET /api/search |  |  |  |  |  |
| LLM text routes | servizio o API |  | Documentation site | Vercel | Plain-text exports of the documentation for language models, built from the compiled MDX. | apps/www/app/(llms), apps/www/lib/llms-utils.ts | `[{"at": "apps/www/app/(llms)/llms-full.txt/route.ts:6", "has": "export async function GET()"}]` | GET /llms.txt, GET /llms.txt/[...slug], GET /llms-full.txt, GET /llms-components.txt, GET /llms-charts.txt, GET /llms-styling.txt, GET /llms-theming.txt, GET /llms-v3-migration.txt, GET /llms-component, GET /llms-component/[component] |  |  |  |  |  |
| Open Graph image route | servizio o API |  | Documentation site | Vercel | Edge route that renders social preview images. | apps/www/app/og, apps/www/components/open-graph-image.tsx | `[{"at": "apps/www/app/og/route.tsx:5", "has": "export const runtime = \"edge\""}]` | GET /og |  |  |  |  |  |
| Content collections | altro |  | Documentation site |  | MDX documents, blog posts, guides, showcases and shipped stories compiled by Velite into the generated .velite module when next dev or next build starts. | apps/www/content, apps/www/velite.config.ts, apps/www/docs.config.ts | `[{"at": "apps/www/velite.config.ts:36", "has": "content/docs/**/*.mdx"}, {"at": "apps/www/next.config.mjs:49", "has": "await build({ watch: isDev, clean: !isDev })"}]` |  |  |  |  |  |  |
| Registry files | filesystem |  | Documentation site |  | Committed JSON files of component types, examples, theme and compositions, read by the API routes and served as static files to the CLI. | apps/www/public/r, apps/www/public/compositions | `[{"at": "apps/www/lib/read-public-file.ts:6", "has": "\"public\", \"r\", \"types\", filename"}]` |  |  |  |  |  |  |
| Registry generator scripts | altro |  | Documentation site |  | tsx scripts run before the site build that regenerate the registry files from the compositions, the component sources and the default system. | apps/www/scripts, apps/www/utils | `[{"at": "apps/www/package.json:19", "has": "\"prebuild\": \"pnpm generate:composition"}, {"at": "apps/www/scripts/generate-examples.ts:23", "has": "\"r\", \"examples\""}]` |  |  |  |  |  |  |
| Compositions | altro |  | Chakra UI |  | Private package of about 1,400 example components and 60 UI snippets: the source of the docs examples, the CLI snippets and the Storybook color mode. | apps/compositions | `[{"at": "apps/compositions/package.json:5", "has": "Registry for component compositions"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | Chakra UI |  | The published @chakra-ui/react-mcp: an MCP server that gives AI assistants components, props, examples, theme, migration guidance and Pro templates. | apps/mcp | `[{"at": "apps/mcp/package.json:3", "has": "The official MCP server for Chakra UI"}]` |  |  |  |  |  |  |
| MCP tools | funzionalità |  | MCP server |  | Ten tools (list_components, get_component_props, get_component_example, get_theme, customize_theme, search_docs, installation, v2_to_v3_code_review, list_component_templates, get_component_templates) registered on one McpServer; the two template tools are off without an API key. | apps/mcp/src/tools, apps/mcp/src/lib, apps/mcp/src/server.ts | `[{"at": "apps/mcp/src/tools/index.ts:33", "has": "tools.filter((tool) => !tool.disabled?.(config))"}, {"at": "apps/mcp/src/lib/fetch.ts:29", "has": "const CHAKRA_BASE_URL = \"https://chakra-ui.com\""}]` |  |  |  |  |  |  |
| MCP HTTP endpoints | servizio o API |  | MCP server | Vercel | Express app with Streamable HTTP and legacy SSE transports; listens on PORT outside production and is exported for Vercel. | apps/mcp/src/http.ts, apps/mcp/vercel.json | `[{"at": "apps/mcp/src/http.ts:19", "has": "app.post(\"/mcp\""}, {"at": "apps/mcp/src/http.ts:155", "has": "export default app"}]` | POST /mcp, GET /mcp, DELETE /mcp, GET /sse, POST /messages, GET /, GET /health |  |  |  |  |  |
| MCP stdio transport | servizio o API |  | MCP server |  | The chakra-ui-mcp binary: the same tools over standard input and output. | apps/mcp/src/stdio.ts | `[{"at": "apps/mcp/src/stdio.ts:11", "has": "new StdioServerTransport()"}]` |  |  |  |  |  |  |
| MCP release script | altro |  | MCP server |  | Publishes the MCP package with release-it, outside changesets. | apps/mcp/scripts/release.sh, apps/mcp/release-it.json | `[{"at": "apps/mcp/scripts/release.sh:32", "has": "pnpm release-it"}]` |  |  |  |  |  |  |
| Storybook | applicazione |  | Chakra UI | Browser | The component workshop of the library: about 125 story files rendered with a system built from the library sources. | .storybook, packages/react/__stories__ | `[{"at": ".storybook/main.ts:4", "has": "../packages/react/__stories__/*.stories.tsx"}, {"at": "package.json:34", "has": "storybook dev -p 6006"}]` |  |  |  |  |  |  |
| Sandboxes | altro |  | Chakra UI |  | Twelve private demo apps that check the library inside each supported framework and rendering setup. | sandbox | `[{"at": "pnpm-workspace.yaml:3", "has": "sandbox/**"}]` |  |  |  |  |  |  |
| Vite TypeScript sandbox | applicazione |  | Sandboxes | Browser | Vite and TypeScript single-page demo. | sandbox/vite-ts | `[{"at": "sandbox/vite-ts/package.json:2", "has": "\"name\": \"vite-ts\""}]` |  |  |  |  |  |  |
| Vite JSX sandbox | applicazione |  | Sandboxes | Browser | Vite demo in plain JavaScript with JSX snippets. | sandbox/vite-jsx | `[{"at": "sandbox/vite-jsx/package.json:2", "has": "\"name\": \"vite-jsx\""}]` |  |  |  |  |  |  |
| Iframe sandbox | applicazione |  | Sandboxes | Browser | Renders Chakra inside an iframe with its own Emotion cache. | sandbox/iframe | `[{"at": "sandbox/iframe/package.json:2", "has": "\"name\": \"sandbox-iframe\""}]` |  |  |  |  |  |  |
| Shadow DOM sandbox | applicazione |  | Sandboxes | Browser | Renders Chakra inside a shadow root. | sandbox/shadow-dom | `[{"at": "sandbox/shadow-dom/package.json:2", "has": "\"name\": \"shadow-dom\""}]` |  |  |  |  |  |  |
| Next.js App Router sandbox | applicazione |  | Sandboxes | Browser | Next.js App Router demo with a dialog reproduction page. | sandbox/next-app | `[{"at": "sandbox/next-app/package.json:2", "has": "\"name\": \"next-app\""}]` |  |  |  |  |  |  |
| Next.js streaming sandbox | applicazione |  | Sandboxes | Browser | Next.js App Router demo of streamed rendering, optionally with an Emotion registry. | sandbox/next-app-streaming | `[{"at": "sandbox/next-app-streaming/package.json:6", "has": "next dev --webpack --port 3010"}]` |  |  |  |  |  |  |
| Next.js Pages Router sandbox | applicazione |  | Sandboxes | Browser | Next.js Pages Router demo. | sandbox/next-pages | `[{"at": "sandbox/next-pages/package.json:2", "has": "\"name\": \"next-pages\""}]` |  |  |  |  |  |  |
| Remix sandbox | applicazione |  | Sandboxes | Browser | Remix demo with server-side Emotion extraction. | sandbox/remix-ts | `[{"at": "sandbox/remix-ts/package.json:2", "has": "\"name\": \"remix-ts\""}]` |  |  |  |  |  |  |
| React Router sandbox | applicazione |  | Sandboxes | Browser | React Router framework-mode demo with server rendering and a Dockerfile. | sandbox/react-router | `[{"at": "sandbox/react-router/package.json:2", "has": "\"name\": \"react-router-ts\""}]` |  |  |  |  |  |  |
| TanStack Router sandbox | applicazione |  | Sandboxes | Browser | TanStack Router demo with file routes. | sandbox/tanstack-router | `[{"at": "sandbox/tanstack-router/package.json:2", "has": "\"name\": \"tanstack-router-ts\""}]` |  |  |  |  |  |  |
| Panda preset sandbox | applicazione |  | Sandboxes | Browser | Vite demo styled by Panda CSS with the Chakra preset. | sandbox/panda-preset | `[{"at": "sandbox/panda-preset/panda.config.ts:4", "has": "presets: [\"@chakra-ui/panda-preset\"]"}]` |  |  |  |  |  |  |
| Storybook sandbox | applicazione |  | Sandboxes | Browser | A minimal Storybook that consumes the library as a package. | sandbox/storybook-ts | `[{"at": "sandbox/storybook-ts/package.json:8", "has": "storybook dev -p 6008"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Chakra UI |  | Package build scripts, test configuration, git hooks, changesets and the GitHub Actions workflows. | .github, scripts, .changeset, .husky, renovate.json, vite.config.ts, vitest.setup.ts, eslint.config.mjs | `[{"at": ".github/workflows/quality.yml:1", "has": "name: Quality"}]` |  |  |  |  |  |  |
| Package build scripts | altro |  | Repository automation |  | Rollup build of each published package into dist (ESM and CJS) with tsc declarations, and the prepack rewrite of the dev export conditions. | scripts/build, scripts/conditions.ts | `[{"at": "scripts/build/build.ts:17", "has": "export async function buildProject"}, {"at": "scripts/build/build.ts:46", "has": "await rollup.rollup(config)"}]` |  |  |  |  |  |  |
| Test setup | altro |  | Repository automation |  | The root Vitest configuration: jsdom, aliases to the package sources, every *test.ts(x) of the repository. | vite.config.ts, vitest.setup.ts | `[{"at": "vite.config.ts:18", "has": "include: [\"**/*test.{ts,tsx}\"]"}]` |  |  |  |  |  |  |
| Quality workflow | altro |  | Repository automation |  | Build, tests, ESLint, type check and Prettier on pushes and pull requests to main. | .github/workflows/quality.yml, .github/composite-actions/install/action.yml | `[{"at": ".github/workflows/quality.yml:23", "has": "run: pnpm build"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Repository automation |  | On pushes to main that touch packages or changesets: tests, build, changesets version pull request or npm publish, and a Slack announcement. | .github/workflows/release.yml, .changeset/config.json, scripts/slack.ts | `[{"at": ".github/workflows/release.yml:46", "has": "uses: changesets/action@v1"}, {"at": ".github/workflows/release.yml:58", "has": "run: pnpm slack"}]` |  |  |  |  |  |  |
| Stale issue job | lavoro a orario |  | Repository automation |  | Daily job that labels and closes inactive issues and pull requests. | .github/workflows/issue-stale.yml | `[{"at": ".github/workflows/issue-stale.yml:5", "has": "cron: \"0 1 * * *\""}]` |  |  |  |  |  |  |
| Git hooks | altro |  | Repository automation |  | Husky hooks: Prettier on staged files before a commit and conventional commit messages. | .husky, .lintstagedrc, .commitlintrc | `[{"at": ".husky/pre-commit:1", "has": "npx lint-staged"}, {"at": ".husky/commit-msg:1", "has": "npx commitlint --edit"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | A developer who uses the CLI, the codemod and the library in a project, or a contributor who runs Storybook, the sandboxes and the build. |  | `[{"at": "CONTRIBUTING.md:67", "has": "pnpm storybook"}]` |  | CONTRIBUTING.md:55, packages/cli/src/index.ts:21 |  |  |  |  |
| Site visitor | attore | external |  |  | A person reading chakra-ui.com. |  | `[{"at": "apps/www/app/page.tsx:47", "has": "export default function Page()"}]` |  | apps/www/app/page.tsx:47 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that renders the site, Storybook, the sandboxes and every app built with the library. |  | `[{"at": "apps/www/package.json:6", "has": "next dev"}]` |  | apps/www/package.json:6, sandbox/vite-ts/index.html, .storybook/main.ts:7 |  |  |  |  |
| Caller application | applicazione | external |  |  | Any React app that installs @chakra-ui/react (and charts), wraps its tree in ChakraProvider and renders components. |  | `[{"at": "packages/react/package.json:51", "has": "\"react\": \">=18\""}]` |  | packages/react/package.json:50, packages/react/src/styled-system/provider.tsx:18 | piattaforma di integrazione | React application that renders Chakra UI components | in-process imports of the published packages |  |
| Project files | filesystem | external |  |  | The source tree and node_modules of the developer's project: theme files read by typegen, snippets, blocks and ejected theme written by the CLI, files rewritten by the codemod. |  | `[{"at": "packages/codemod/src/run-transform.ts:187", "has": "fs.writeFileSync(sourceFile.getFilePath(), formatted)"}]` |  | packages/cli/src/commands/snippet.ts:109, packages/codemod/src/run-transform.ts:187, packages/cli/src/commands/typegen.ts:25 |  |  |  |  |
| Package dist folders | filesystem | external |  |  | The untracked dist folders the build writes into each published package. |  | `[{"at": "scripts/build/build.ts:23", "has": "const distDir = join(dir, \"dist\")"}]` |  | scripts/build/build.ts:23, .gitignore:4 |  |  |  |  |
| AI assistant | servizio o API | external |  |  | Claude, Cursor, Codex or any MCP client that starts the stdio binary or calls the HTTP endpoint, and tools that read llms.txt. |  | `[{"at": "apps/mcp/README.md:3", "has": "An MCP server providing AI assistants"}]` |  | apps/mcp/src/stdio.ts:11, apps/mcp/src/http.ts:19, apps/www/app/(llms)/llms.txt/route.ts:5 | piattaforma di integrazione | MCP client and language model that consume Chakra documentation | MCP over stdio or HTTP, and plain-text llms.txt downloads |  |
| Chakra UI Pro API | servizio o API | external |  |  | pro.chakra-ui.com, which lists Pro blocks and returns their code to an authorised key. |  | `[{"at": "packages/cli/src/utils/fetch.ts:90", "has": "https://pro.chakra-ui.com/api/blocks"}]` |  | packages/cli/src/utils/fetch.ts:90, apps/mcp/src/lib/fetch.ts:30 | provider | source of premium blocks and templates | HTTPS JSON API with an x-api-key header |  |
| GitHub | servizio o API | external |  |  | Hosts chakra-ui/chakra-ui; the site reads its star count and the release workflow opens version pull requests and GitHub changelogs. |  | `[{"at": "apps/www/lib/get-github-stars.ts:11", "has": "octokit.repos.get({"}]` |  | apps/www/lib/get-github-stars.ts:11, .changeset/config.json:4 | provider | source repository, star count and release notes | REST API through Octokit, and changesets release pull requests | github |
| npm | servizio o API | external |  |  | registry.npmjs.org: receives the published packages, serves them to projects and the codemod's installs, and reports monthly downloads to the site. |  | `[{"at": "apps/www/lib/get-npm-downloads.ts:8", "has": "https://api.npmjs.org/downloads/point/last-month/@chakra-ui/react"}]` |  | .github/workflows/release.yml:48, apps/www/lib/get-npm-downloads.ts:8, .github/composite-actions/install/action.yml:14 | provider | package registry and download statistics | publishing with changesets and release-it, install through package managers, downloads API | npm |
| Discord | servizio o API | external |  |  | The Chakra UI Discord server, whose approximate member count the home page shows. |  | `[{"at": "apps/www/lib/get-discord-members.ts:8", "has": "https://discord.com/api/v9/invites/chakra-ui"}]` |  | apps/www/lib/get-discord-members.ts:8 | provider | community member count | public invite API | discord |
| Ark UI types API | servizio o API | external |  |  | ark-ui.com/api/types/react, whose prop types of the Ark UI primitives generate-types merges into the component types registry. |  | `[{"at": "apps/www/scripts/generate-types.ts:24", "has": "http://ark-ui.com/api/types/react"}]` |  | apps/www/scripts/generate-types.ts:24 | provider | source of the Ark UI component prop types | HTTP JSON requests from the types generator script |  |
| Open Collective | servizio o API | external |  |  | The chakra-ui collective, whose sponsors the home page lists. |  | `[{"at": "apps/www/lib/get-sponsors.ts:38", "has": "https://api.opencollective.com/graphql/v2"}]` |  | apps/www/lib/get-sponsors.ts:38, apps/www/lib/get-sponsors.ts:197 | provider | source of the sponsors list | GraphQL and JSON API |  |
| Plausible | servizio o API | external |  |  | Web analytics loaded by the site layout in production. |  | `[{"at": "apps/www/app/layout.tsx:88", "has": "https://plausible.io/js/plausible.js"}]` |  | apps/www/app/layout.tsx:88 | provider | page view analytics | tracking script in production pages | plausible |
| Slack | servizio o API | external |  |  | Receives a message with the new version after a publish. |  | `[{"at": "scripts/slack.ts:21", "has": "const response = await fetch(url, {"}]` |  | scripts/slack.ts:21, .github/workflows/release.yml:58 | provider | release announcements | incoming webhook | slack |
| StackBlitz | servizio o API | external |  |  | Opens a docs example as an editable Vite project. |  | `[{"at": "apps/www/lib/stackblitz.ts:237", "has": "sdk.openProject("}]` |  | apps/www/lib/stackblitz.ts:237, apps/www/package.json:43 | piattaforma di integrazione | online editor for examples | StackBlitz SDK opening a generated project |  |
| Vercel | servizio o API | external |  |  | Runs chakra-ui.com and the MCP HTTP endpoint; its project settings are outside the repository. |  | `[{"at": "apps/mcp/vercel.json:5", "has": "\"destination\": \"/api\""}]` |  | apps/www/lib/constants.ts:2, apps/mcp/vercel.json:5, apps/mcp/src/http.ts:154 | provider | hosting of the documentation site and the MCP HTTP server | deployment with platform environment variables and a rewrite to the exported Express app | vercel |
| Github Actions | servizio o API | external |  |  | Runs the quality, release and stale issue workflows. |  | `[{"at": ".github/workflows/quality.yml:14", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/quality.yml:3, .github/workflows/release.yml:3, .github/workflows/issue-stale.yml:2 | provider | CI and release runner | workflows on push, pull request, schedule and manual dispatch | github.actions |
| Renovate | servizio o API | external |  |  | Opens grouped dependency update pull requests, automerging minor and patch updates. |  | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}]` |  | renovate.json | provider | dependency update bot | repository configuration read by the bot | renovate |

## 4. Flows

### Styled component rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Styled system, Default theme, Components, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Caller application | a React tree wrapped in ChakraProvider renders a component |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | class names on the elements and their rules in the document's style sheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Default theme | Styled system | default tokens, recipes and conditions | legge | packages/react/src/preset.ts:7 | createSystem(defaultConfig) |
| 2 | Caller application | Styled system | the system passed to ChakraProvider | chiama | packages/react/src/styled-system/provider.tsx:21 | <ChakraContextProvider value={sys}> |
| 3 | Caller application | Components | component props | chiama | packages/react/src/components/button/button.tsx:49 | export const Button = forwardRef |
| 4 | Components | Styled system | recipe key and variant props | chiama | packages/react/src/styled-system/create-recipe-context.tsx:32 | const recipe = useRecipe({ |
| 5 | Styled system | Browser | serialized CSS rules and global styles | scrive | packages/react/src/styled-system/factory.tsx:57 | insertStyles(cache, serialized, isStringTag) |

### Chart rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Charts, Styled system, Components |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Caller application | a Chart.Root with Recharts children renders |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Charts | an SVG chart coloured from the theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Charts | chart data and series | chiama | packages/charts/src/chart/chart.tsx:64 | export function ChartRoot |
| 2 | Styled system | Charts | colour token values of the series | legge | packages/charts/src/use-chart.ts:48 | sys.token(`colors.${key}`, key) |
| 3 | Charts | Components | legend and tooltip layout | chiama | packages/charts/src/chart/chart.tsx:13 | defineStyle, |

### Theme typings generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Typegen command, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra typegen <source> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | *.gen.ts typings under @chakra-ui/react's types/styled-system/generated, or --outdir |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Typegen command | the theme file path and flags | attiva | packages/cli/src/commands/typegen.ts:41 | new Command("typegen") |
| 2 | Project files | Typegen command | the theme file and its imports, bundled with esbuild | legge | packages/cli/src/commands/typegen.ts:65 | await io.read(source |
| 3 | Typegen command | Project files | conditions, recipes, prop types, tokens and system typings | scrive | packages/cli/src/commands/typegen.ts:103 | io.write(flags.outdir, "conditions.gen" |

### Snippet installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Snippet command, Registry client, Registry files, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra snippet add |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | components/ui snippet files, as TSX or JSX |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Snippet command | snippet ids or --all | attiva | packages/cli/src/commands/snippet.ts:30 | new Command("add") |
| 2 | Snippet command | Registry client | request for the composition index | chiama | packages/cli/src/commands/snippet.ts:54 | await fetchCompositions() |
| 3 | Registry files | Registry client | composition index and composition files | legge | packages/cli/src/utils/fetch.ts:72 | /compositions/index.json |
| 4 | Snippet command | Project files | snippet source files | scrive | packages/cli/src/commands/snippet.ts:109 | await writeFile( |

### Pro block installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Blocks command, Registry client, Chakra UI Pro API, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra blocks add with CHAKRA_UI_PRO_API_KEY set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | the block's files in --outdir |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Blocks command | block category, id and variant | attiva | packages/cli/src/commands/blocks.ts:55 | new Command("add") |
| 2 | Blocks command | Registry client | block category, id and the API key | chiama | packages/cli/src/commands/blocks.ts:168 | await fetchProBlock(category, id, apiKey) |
| 3 | Registry client | Chakra UI Pro API | block request with x-api-key | chiama | packages/cli/src/utils/fetch.ts:162 | https://pro.chakra-ui.com/api/blocks/${category}/${id} |
| 4 | Blocks command | Project files | block source files | scrive | packages/cli/src/commands/blocks.ts:205 | await writeFile(outPath, content, "utf-8") |

### Component documentation lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Docs lookup commands, Registry client, Docs data API, Registry files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra component props <name> (also list, example, docs and theme) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Docs lookup commands | props, examples or search results printed in the terminal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docs lookup commands | component name or search query | attiva | packages/cli/src/commands/component.ts:13 | new Command("component") |
| 2 | Docs lookup commands | Registry client | request for the component props | chiama | packages/cli/src/commands/component.ts:69 | await fetchComponentProps(component) |
| 3 | Registry client | Docs data API | GET /api/types/{component} | chiama | packages/cli/src/utils/fetch.ts:113 | /api/types/${component} |
| 4 | Registry files | Docs data API | component types JSON | legge | apps/www/app/api/types/[component]/route.ts:19 | await readTypesFile(`${actualComponent}.json`) |

### Theme ejection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Eject command, Default theme, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra eject --outdir <dir> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | an editable copy of the default theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Eject command | output folder | attiva | packages/cli/src/commands/eject.ts:23 | new Command("eject") |
| 2 | Default theme | Eject command | default tokens, recipes and styles | legge | packages/cli/src/commands/eject.ts:84 | defaultConfig.theme?.tokens |
| 3 | Eject command | Project files | theme source files | scrive | packages/cli/src/commands/eject.ts:339 | writeFile(filePath, await pretty(item.content)) |

### Version 3 upgrade

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Upgrade command, Transforms, Project files, npm, Snippet command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | chakra-codemod upgrade on a clean git tree |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | v3 dependencies, migrated sources, optional snippets and chakra-codemod-report.md |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Upgrade command | target revision and options | attiva | packages/codemod/src/index.ts:22 | .command("upgrade [revision]") |
| 2 | Upgrade command | npm | packages to install and to remove | chiama | packages/codemod/src/upgrade.ts:136 | runResolved(agent, "add", packagesToInstall) |
| 3 | Upgrade command | Transforms | transform name and project folder | chiama | packages/codemod/src/upgrade.ts:248 | await runTransform(name, process.cwd() |
| 4 | Project files | Transforms | TypeScript and JavaScript sources | legge | packages/codemod/src/run-transform.ts:100 | project.addSourceFilesAtPaths( |
| 5 | Transforms | Project files | rewritten and formatted sources | scrive | packages/codemod/src/run-transform.ts:187 | fs.writeFileSync(sourceFile.getFilePath(), formatted) |
| 6 | Upgrade command | Snippet command | snippet add through the package manager | chiama | packages/codemod/src/upgrade.ts:164 | "@chakra-ui/cli", "snippet", "add" |
| 7 | Upgrade command | Project files | migration report | scrive | packages/codemod/src/upgrade.ts:463 | chakra-codemod-report.md |

### Documentation reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Browser, Documentation pages, Content collections, Compositions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | opens /docs/... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | the documentation page with live examples |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Documentation pages | the page address | attiva | apps/www/app/docs/[...slug]/page.tsx:20 | export default async function Page |
| 2 | Content collections | Documentation pages | compiled MDX document, table of contents and links | legge | apps/www/app/docs/[...slug]/page.tsx:23 | const page = docs.find( |
| 3 | Compositions | Documentation pages | live example components | legge | apps/www/components/example.tsx:27 | import(`../../compositions/src/${scope}/${name}`) |
| 4 | Documentation pages | Browser | rendered documentation page | trasferisce | apps/www/app/docs/[...slug]/page.tsx:20 | export default async function Page |

### Example opening in StackBlitz

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Site visitor, StackBlitz export, Docs data API, Registry files, StackBlitz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | clicks the StackBlitz button of an example |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | StackBlitz | a new editable project in a new tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | StackBlitz export | example id | attiva | apps/www/components/stackblitz-button.tsx:10 | openInStackblitzReact(id) |
| 2 | StackBlitz export | Docs data API | GET /api/example/{id} | chiama | apps/www/lib/stackblitz.ts:155 | const response = await fetch(url) |
| 3 | Registry files | Docs data API | examples of the component | legge | apps/www/app/api/example/[id]/route.ts:29 | await readExampleFile(`${component}.json`) |
| 4 | StackBlitz export | StackBlitz | a Vite project with the example and provider snippets | chiama | apps/www/lib/stackblitz.ts:237 | sdk.openProject( |

### Documentation export for language models

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | AI assistant, LLM text routes, Content collections |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | AI assistant | GET /llms.txt and the llms-*.txt files |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AI assistant | plain-text documentation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | LLM text routes | GET /llms-full.txt | chiama | apps/www/app/(llms)/llms-full.txt/route.ts:6 | export async function GET() |
| 2 | Content collections | LLM text routes | the LLM-ready text of every document | legge | apps/www/app/(llms)/llms-full.txt/route.ts:1 | import { docs } from "@/.velite" |

### Component knowledge for AI assistants

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant, MCP stdio transport, MCP HTTP endpoints, MCP tools, Docs data API, Registry files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | AI assistant | an MCP tool call such as get_component_props |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AI assistant | component lists, props, examples, theme or search results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | MCP stdio transport | MCP tool calls over standard input | chiama | apps/mcp/src/stdio.ts:11 | new StdioServerTransport() |
| 2 | AI assistant | MCP HTTP endpoints | MCP tool calls over Streamable HTTP | chiama | apps/mcp/src/http.ts:19 | app.post("/mcp" |
| 3 | MCP stdio transport | MCP tools | tool registration | chiama | apps/mcp/src/stdio.ts:7 | await initializeTools(server |
| 4 | MCP HTTP endpoints | MCP tools | tool registration with the request's API key | chiama | apps/mcp/src/http.ts:45 | await initializeTools(server |
| 5 | MCP tools | Docs data API | GET /api/types, /api/theme, /api/search | chiama | apps/mcp/src/lib/fetch.ts:82 | createChakraUrl("/api/types") |
| 6 | Registry files | Docs data API | types index | legge | apps/www/app/api/types/route.ts:6 | await readTypesFile("index.json") |

### Premium template retrieval

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant, MCP HTTP endpoints, MCP tools, Chakra UI Pro API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | AI assistant | list_component_templates or get_component_templates |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AI assistant | Pro block code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | MCP HTTP endpoints | MCP initialisation with an x-api-key header | chiama | apps/mcp/src/http.ts:21 | req.headers["x-api-key"] |
| 2 | MCP HTTP endpoints | MCP tools | tool configuration with the API key | chiama | apps/mcp/src/http.ts:45 | await initializeTools(server |
| 3 | MCP tools | Chakra UI Pro API | block list and block request | chiama | apps/mcp/src/lib/fetch.ts:115 | createProUrl("/api/blocks") |

### Community statistics display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Community statistics, GitHub, npm, Discord, Open Collective, Home page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home page | GET / rendered on the server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home page | community figures and sponsor logos |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community statistics | GitHub | repository request | chiama | apps/www/lib/get-github-stars.ts:11 | octokit.repos.get({ |
| 2 | Community statistics | npm | monthly downloads request | chiama | apps/www/lib/get-npm-downloads.ts:8 | api.npmjs.org/downloads |
| 3 | Community statistics | Discord | invite with counts request | chiama | apps/www/lib/get-discord-members.ts:8 | with_counts=true |
| 4 | Community statistics | Open Collective | sponsors query | chiama | apps/www/lib/get-sponsors.ts:38 | api.opencollective.com/graphql/v2 |
| 5 | Community statistics | Home page | stars, downloads, members and sponsors | legge | apps/www/components/site/stat.section.tsx:82 | getGithubStars() |

### Page view analytics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Documentation site, Plausible |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation site | any page in production |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plausible | a recorded page view for chakra-ui.com |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation site | Plausible | page views | chiama | apps/www/app/layout.tsx:88 | plausible.io/js/plausible.js |

### Registry generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Registry generator scripts, Compositions, Components, Default theme, Ark UI types API, Registry files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm www build (prebuild) or generate:types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Registry files | public/r and public/compositions rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Registry generator scripts | site build | attiva | apps/www/package.json:19 | "prebuild": "pnpm generate:composition |
| 2 | Compositions | Registry generator scripts | snippet sources | legge | apps/www/scripts/composition.ts:97 | readFileSync(filePath, "utf-8") |
| 3 | Components | Registry generator scripts | component folders and their prop types | legge | apps/www/utils/get-component-list.ts:10 | "packages", "react", "src", "components" |
| 4 | Default theme | Registry generator scripts | theme specification | legge | apps/www/scripts/generate-theme.ts:21 | defaultSystem.query |
| 5 | Registry generator scripts | Ark UI types API | request for the Ark UI prop types of each component | chiama | apps/www/scripts/generate-types.ts:24 | fetch(`http://ark-ui.com/api/types/react${arg}`) |
| 6 | Registry generator scripts | Registry files | types, examples, theme and composition JSON | scrive | apps/www/scripts/generate-types.ts:381 | writeFileSync(`${outDir}/${dir}.json` |

### Library token typings regeneration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Typegen command, Default theme, Styled system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm build:tokens-dev |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Styled system | packages/react/src/styled-system/generated/*.gen.ts rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Typegen command | the library preset path | attiva | package.json:16 | cross-env LOCAL=1 chakra typegen packages/react/src/preset.ts |
| 2 | Default theme | Typegen command | the default system | legge | package.json:16 | packages/react/src/preset.ts |
| 3 | Typegen command | Styled system | generated .gen.ts typings | scrive | packages/cli/src/commands/typegen.ts:29 | join(root, "styled-system", "generated") |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package build scripts, Component library, Package dist folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm build or pnpm build:fast |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Package dist folders | dist/esm, dist/cjs and dist/types of each package |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Package build scripts | build of every published package | attiva | package.json:17 | pnpm --filter=./packages/* build |
| 2 | Component library | Package build scripts | package sources and package.json exports | legge | scripts/build/main.ts:11 | readPackageJson(cwd) |
| 3 | Package build scripts | Package dist folders | ESM and CJS bundles and declarations | scrive | scripts/build/build.ts:46 | await rollup.rollup(config) |

### Panda preset theme sync

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Eject command, Default theme, Panda preset |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm panda theme (also run by prebuild) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Panda preset | packages/panda-preset/src rewritten and adapted for Panda |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Panda preset | theme regeneration | attiva | packages/panda-preset/package.json:37 | "theme": "pnpm theme:eject && pnpm theme:sync" |
| 2 | Default theme | Eject command | default tokens and recipes | legge | packages/cli/src/commands/eject.ts:96 | defaultConfig.theme?.recipes |
| 3 | Eject command | Panda preset | ejected theme sources in src | scrive | packages/panda-preset/package.json:35 | chakra eject --outdir=src |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Quality workflow, Package build scripts, Test setup, Library tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request on main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Quality workflow | build, test, lint, type and format checks reported on the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Quality workflow | push or pull request to main | attiva | .github/workflows/quality.yml:4 | push: |
| 2 | Quality workflow | Package build scripts | pnpm build | chiama | .github/workflows/quality.yml:23 | run: pnpm build |
| 3 | Quality workflow | Test setup | pnpm test | chiama | .github/workflows/quality.yml:36 | run: pnpm test |
| 4 | Test setup | Library tests | test files to run | chiama | vite.config.ts:18 | **/*test.{ts,tsx} |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release workflow, Package build scripts, npm, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to main under packages/ or .changeset/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm | new versions of the fixed @chakra-ui/* group, or a release pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflow | push to main touching packages or changesets | attiva | .github/workflows/release.yml:4 | push: |
| 2 | Release workflow | Package build scripts | pnpm build | chiama | .github/workflows/release.yml:42 | run: pnpm build |
| 3 | Release workflow | GitHub | version packages pull request | chiama | .github/workflows/release.yml:49 | ci(changesets): version packages |
| 4 | Release workflow | npm | published packages | trasferisce | .github/workflows/release.yml:48 | publish: pnpm release |

### Release announcement

| field | value |
| --- | --- |
| area | comunicazioni |
| types | devops |
| nodes | Release workflow, Slack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Release workflow | changesets output published == 'true' |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Slack | a release message in the team channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release workflow | Slack | project, version and changelog link | chiama | scripts/slack.ts:21 | await fetch(url, { |

### MCP server release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, MCP release script, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm mcp release with NPM_TOKEN |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm | a new @chakra-ui/react-mcp version, tag and GitHub release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | MCP release script | release arguments | attiva | apps/mcp/package.json:24 | "release": "scripts/release.sh" |
| 2 | MCP release script | npm | the @chakra-ui/react-mcp package | trasferisce | apps/mcp/scripts/release.sh:32 | pnpm release-it |

### Stale issue closing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Stale issue job, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale issue job | every day at 01:00 UTC, or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | inactive issues and pull requests labelled stale and closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale issue job | GitHub | stale labels, comments and closures | chiama | .github/workflows/issue-stale.yml:17 | uses: actions/stale@v10 |

### Dependency update pull requests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Renovate, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | early Monday schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | dependency pull requests, minor and patch automerged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Renovate | GitHub | grouped dependency update pull requests | chiama | renovate.json:4 | schedule:earlyMondays |

### Commit checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Git hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | git commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Git hooks | staged files formatted with Prettier, non-conventional messages refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Git hooks | staged files and commit message | attiva | .husky/pre-commit:1 | npx lint-staged |

### Component story browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Storybook, Styled system, Components, Compositions, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm storybook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | the component stories on port 6006 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Storybook | Storybook dev server | attiva | package.json:34 | storybook dev -p 6006 |
| 2 | Storybook | Styled system | a system with the site fonts | chiama | .storybook/preview.tsx:11 | const system = createSystem(defaultConfig |
| 3 | Components | Storybook | components rendered by the stories | legge | packages/react/__stories__/button.stories.tsx:2 | import { Box } from "../src" |
| 4 | Compositions | Storybook | color mode provider | legge | .storybook/preview.tsx:4 | apps/compositions/src/ui/color-mode |
| 5 | Storybook | Browser | stories | trasferisce | .storybook/main.ts:7 | @storybook/react-vite |

### Framework integration check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Vite TypeScript sandbox, Vite JSX sandbox, Iframe sandbox, Shadow DOM sandbox, Next.js App Router sandbox, Next.js streaming sandbox, Next.js Pages Router sandbox, Remix sandbox, React Router sandbox, TanStack Router sandbox, Panda preset sandbox, Storybook sandbox, Components, Styled system, Panda preset |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm dev in a sandbox folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Developer | the library rendered in that framework's setup |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Vite TypeScript sandbox | dev server | attiva | sandbox/vite-ts/package.json:6 | "dev": "vite" |
| 2 | Components | Vite TypeScript sandbox | components | legge | sandbox/vite-ts/src/App.tsx:12 | from "@chakra-ui/react" |
| 3 | Developer | Vite JSX sandbox | dev server | attiva | sandbox/vite-jsx/package.json:7 | "dev": "vite" |
| 4 | Components | Vite JSX sandbox | components | legge | sandbox/vite-jsx/src/App.jsx:2 | from "@chakra-ui/react" |
| 5 | Developer | Iframe sandbox | dev server | attiva | sandbox/iframe/package.json:7 | "dev": "vite" |
| 6 | Components | Iframe sandbox | components | legge | sandbox/iframe/src/App.tsx:1 | from "@chakra-ui/react" |
| 7 | Developer | Shadow DOM sandbox | dev server | attiva | sandbox/shadow-dom/package.json:7 | "dev": "vite" |
| 8 | Components | Shadow DOM sandbox | components | legge | sandbox/shadow-dom/src/App.tsx:1 | from "@chakra-ui/react" |
| 9 | Developer | Next.js App Router sandbox | dev server | attiva | sandbox/next-app/package.json:6 | "dev": "next" |
| 10 | Components | Next.js App Router sandbox | components | legge | sandbox/next-app/app/dialog-repro/page.tsx:11 | from "@chakra-ui/react" |
| 11 | Developer | Next.js streaming sandbox | dev server on port 3010 | attiva | sandbox/next-app-streaming/package.json:6 | next dev --webpack --port 3010 |
| 12 | Components | Next.js streaming sandbox | components | legge | sandbox/next-app-streaming/app/page.tsx:1 | from "@chakra-ui/react" |
| 13 | Developer | Next.js Pages Router sandbox | dev server | attiva | sandbox/next-pages/package.json:6 | "dev": "next" |
| 14 | Styled system | Next.js Pages Router sandbox | the provider | legge | sandbox/next-pages/Chakra.tsx:2 | ChakraProvider |
| 15 | Developer | Remix sandbox | dev server | attiva | sandbox/remix-ts/package.json:9 | remix vite:dev |
| 16 | Styled system | Remix sandbox | the provider and default system | legge | sandbox/remix-ts/app/components/chakra-provider.tsx:1 | from "@chakra-ui/react" |
| 17 | Developer | React Router sandbox | dev server | attiva | sandbox/react-router/package.json:8 | react-router dev |
| 18 | Components | React Router sandbox | components | legge | sandbox/react-router/app/components/ui/color-mode.tsx:3 | from "@chakra-ui/react" |
| 19 | Developer | TanStack Router sandbox | dev server | attiva | sandbox/tanstack-router/package.json:7 | "dev": "vite" |
| 20 | Components | TanStack Router sandbox | components | legge | sandbox/tanstack-router/src/components/color-mode-toggle.tsx:1 | from "@chakra-ui/react" |
| 21 | Developer | Panda preset sandbox | dev server | attiva | sandbox/panda-preset/package.json:7 | "dev": "vite" |
| 22 | Panda preset | Panda preset sandbox | Panda preset | legge | sandbox/panda-preset/panda.config.ts:4 | @chakra-ui/panda-preset |
| 23 | Developer | Storybook sandbox | Storybook dev server on port 6008 | attiva | sandbox/storybook-ts/package.json:8 | storybook dev -p 6008 |
| 24 | Styled system | Storybook sandbox | provider and system factory | legge | sandbox/storybook-ts/.storybook/preview.tsx:1 | from "@chakra-ui/react" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | packages/react | packages/react/package.json |
| npm-package | packages/charts | packages/charts/package.json |
| npm-package | packages/cli | packages/cli/package.json |
| npm-package | packages/codemod | packages/codemod/package.json |
| npm-package | packages/panda-preset | packages/panda-preset/package.json |
| npm-package | apps/www | apps/www/package.json |
| npm-package | apps/compositions | apps/compositions/package.json |
| npm-package | apps/mcp | apps/mcp/package.json |
| npm-package | sandbox/iframe | sandbox/iframe/package.json |
| npm-package | sandbox/next-app-streaming | sandbox/next-app-streaming/package.json |
| npm-package | sandbox/next-app | sandbox/next-app/package.json |
| npm-package | sandbox/next-pages | sandbox/next-pages/package.json |
| npm-package | sandbox/panda-preset | sandbox/panda-preset/package.json |
| npm-package | sandbox/react-router | sandbox/react-router/package.json |
| npm-package | sandbox/remix-ts | sandbox/remix-ts/package.json |
| npm-package | sandbox/shadow-dom | sandbox/shadow-dom/package.json |
| npm-package | sandbox/storybook-ts | sandbox/storybook-ts/package.json |
| npm-package | sandbox/tanstack-router | sandbox/tanstack-router/package.json |
| npm-package | sandbox/vite-jsx | sandbox/vite-jsx/package.json |
| npm-package | sandbox/vite-ts | sandbox/vite-ts/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | note | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chakra-ui |  | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, yaml, shell | `[{"tool": "pnpm", "version": "12.21.0", "declared_in": "package.json:116"}, {"tool": "node", "version": ">=22.x", "declared_in": "package.json:118"}, {"tool": "node", "version": "24", "declared_in": ".nvmrc:1"}]` | pnpm workspace, vitest, jsdom, testing-library, storybook, changesets, husky, lint-staged, commitlint, eslint, prettier, rollup, esbuild, tsx, typescript-native-preview, github-actions, renovate | the private root of the workspace: it forwards build, dev and filter scripts to the members, runs the single Vitest configuration over every *test.ts(x) and hosts Storybook and the release scripts | no | Private root of the pnpm workspace: scripts that forward build and dev to the packages, the single Vitest configuration, the Storybook of the component library and the release scripts. |
| @chakra-ui/react | library | packages/react | pnpm | packages/react/package.json | pnpm-lock.yaml | typescript, tsx |  | react, emotion, ark-ui, zag-js, pandacss is-valid-prop, rollup |  | no | Responsive and accessible React UI components built with React and Emotion, with the styled system and the default theme. |
| @chakra-ui/charts | library | packages/charts | pnpm | packages/charts/package.json | pnpm-lock.yaml | typescript, tsx |  | react, recharts, chakra-ui |  | no | Data visualization components for Chakra UI, built on Recharts. |
| @chakra-ui/cli | cli | packages/cli | pnpm | packages/cli/package.json | pnpm-lock.yaml | typescript, javascript |  | node, commander, clack prompts, esbuild, babel, recast, chokidar, prettier, undici, zod, dotenv, vitest |  | yes | The chakra command line: generates theme typings, ejects the theme and adds component snippets from the docs registry. |
| @chakra-ui/codemod | cli | packages/codemod | pnpm | packages/codemod/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "node", "version": ">=22", "declared_in": "packages/codemod/package.json:81"}]` | node, commander, clack prompts, ts-morph, prettier, semver, package-manager-detector, vitest |  | yes | Command line of codemods that migrate and transform Chakra UI codebases across versions. |
| @chakra-ui/panda-preset | library | packages/panda-preset | pnpm | packages/panda-preset/package.json | pnpm-lock.yaml | typescript |  | panda css, chakra cli |  | no | Panda CSS preset with the Chakra UI theme, ejected from @chakra-ui/react. |
| @chakra-ui/www | web | apps/www | pnpm | apps/www/package.json | pnpm-lock.yaml | typescript, tsx, mdx, javascript, css |  | next.js, react, next-themes, velite, mdx, shiki, fuse.js, stackblitz sdk, octokit, ts-morph, plausible, vercel |  | yes | The Chakra UI documentation site, a Next.js app whose JSON API feeds the CLI and the MCP server. |
| @chakra-ui/compositions | library | apps/compositions | pnpm | apps/compositions/package.json | pnpm-lock.yaml | tsx, typescript |  | react, tiptap, react-hook-form, tanstack table, recharts, shiki, next-themes |  | no | Registry of component compositions and examples, source files imported by the docs site and the Storybook. |
| @chakra-ui/react-mcp | service | apps/mcp | pnpm | apps/mcp/package.json | pnpm-lock.yaml | typescript, shell |  | model context protocol sdk, express, zod, tsup, release-it, vercel |  | yes | The official MCP server for Chakra UI, over stdio and over HTTP with Express. |
| sandbox-iframe | web | sandbox/iframe | pnpm | sandbox/iframe/package.json | pnpm-lock.yaml | tsx, typescript, html |  | vite, react, emotion cache, react-frame-component |  | yes | Vite sandbox that renders Chakra UI inside an iframe with its own Emotion cache. |
| next-app-streaming | web | sandbox/next-app-streaming | pnpm | sandbox/next-app-streaming/package.json | pnpm-lock.yaml | tsx, typescript |  | next.js, react, emotion cache |  | yes | Next.js App Router sandbox of Chakra UI with streamed Emotion styles. |
| next-app | web | sandbox/next-app | pnpm | sandbox/next-app/package.json | pnpm-lock.yaml | tsx, typescript |  | next.js, react |  | yes | Next.js App Router sandbox of Chakra UI. |
| next-pages | web | sandbox/next-pages | pnpm | sandbox/next-pages/package.json | pnpm-lock.yaml | tsx, typescript |  | next.js, react |  | yes | Next.js Pages Router sandbox of Chakra UI. |
| panda-preset | web | sandbox/panda-preset | pnpm | sandbox/panda-preset/package.json | pnpm-lock.yaml | tsx, typescript, css, html |  | vite, react, panda css, postcss |  | yes | Vite sandbox that uses the Chakra UI Panda preset with Panda CSS. |
| react-router-ts | web | sandbox/react-router | pnpm | sandbox/react-router/package.json | pnpm-lock.yaml | tsx, typescript, dockerfile | `[{"tool": "node", "version": "24-alpine", "declared_in": "sandbox/react-router/Dockerfile:1"}]` | react router, vite, react, emotion server, docker |  | yes | React Router sandbox of Chakra UI with server rendering. |
| remix-ts | web | sandbox/remix-ts | pnpm | sandbox/remix-ts/package.json | pnpm-lock.yaml | tsx, typescript |  | remix, vite, react, emotion server |  | yes | Remix sandbox of Chakra UI with server rendering. |
| shadow-dom | web | sandbox/shadow-dom | pnpm | sandbox/shadow-dom/package.json | pnpm-lock.yaml | tsx, typescript, html |  | vite, react, react-shadow, emotion cache |  | yes | Vite sandbox that renders Chakra UI inside a shadow DOM. |
| storybook-ts | web | sandbox/storybook-ts | pnpm | sandbox/storybook-ts/package.json | pnpm-lock.yaml | tsx, typescript |  | storybook, react |  | yes | Storybook sandbox of Chakra UI components. |
| tanstack-router-ts | web | sandbox/tanstack-router | pnpm | sandbox/tanstack-router/package.json | pnpm-lock.yaml | tsx, typescript, html |  | tanstack router, vite, react |  | yes | TanStack Router sandbox of Chakra UI on Vite. |
| vite-jsx | web | sandbox/vite-jsx | pnpm | sandbox/vite-jsx/package.json | pnpm-lock.yaml | javascript, html |  | vite, react |  | yes | Vite and React sandbox of Chakra UI in JavaScript. |
| vite-ts | web | sandbox/vite-ts | pnpm | sandbox/vite-ts/package.json | pnpm-lock.yaml | tsx, typescript, html |  | vite, react |  | yes | Vite and React sandbox of Chakra UI in TypeScript. |

## 7. Edges between modules

| kind | from | to | declared_in | at |
| --- | --- | --- | --- | --- |
| workspace dependency | chakra-ui | @chakra-ui/cli | package.json:48 | package.json:15 |
| source alias | chakra-ui | @chakra-ui/react | vite.config.ts:9 | .storybook/preview.tsx:9 |
| source alias | chakra-ui | @chakra-ui/charts | vite.config.ts:10 |  |
| source alias | chakra-ui | @chakra-ui/compositions | vite.config.ts:11, tsconfig.json:6 | .storybook/preview.tsx:4 |
| workspace dependency | @chakra-ui/charts | @chakra-ui/react | packages/charts/package.json:56 | packages/charts/src/use-chart.ts:4 |
| workspace dependency | @chakra-ui/cli | @chakra-ui/react | packages/cli/package.json:78 | packages/cli/src/commands/eject.ts:1 |
| http | @chakra-ui/cli | @chakra-ui/www | packages/cli/src/utils/schema.ts:36 | packages/cli/src/utils/fetch.ts:102 |
| workspace dependency | @chakra-ui/codemod | @chakra-ui/react | packages/codemod/package.json:64 |  |
| process | @chakra-ui/codemod | @chakra-ui/cli | packages/codemod/src/upgrade.ts:164 | packages/codemod/src/upgrade.ts:164 |
| workspace dependency | @chakra-ui/panda-preset | @chakra-ui/cli | packages/panda-preset/package.json:65 | packages/panda-preset/package.json:35 |
| tsconfig path | @chakra-ui/react | @chakra-ui/compositions | packages/react/tsconfig.json:12 | .storybook/preview.tsx:4 |
| workspace dependency | @chakra-ui/www | @chakra-ui/react | apps/www/package.json:23, apps/www/tsconfig.json:26 | apps/www/utils/get-component-list.ts:10 |
| workspace dependency | @chakra-ui/www | @chakra-ui/charts | apps/www/package.json:24, apps/www/tsconfig.json:27 |  |
| path dependency | @chakra-ui/www | @chakra-ui/compositions | apps/www/package.json:28, apps/www/tsconfig.json:28 | apps/www/components/example.tsx:27 |
| workspace dependency | @chakra-ui/compositions | @chakra-ui/charts | apps/compositions/package.json:20 |  |
| workspace dependency | @chakra-ui/compositions | @chakra-ui/react | apps/compositions/package.json:21 |  |
| http | @chakra-ui/react-mcp | @chakra-ui/www | apps/mcp/src/lib/fetch.ts:29 | apps/mcp/src/lib/fetch.ts:82 |
| workspace dependency | sandbox-iframe | @chakra-ui/react | sandbox/iframe/package.json:15 |  |
| workspace dependency | next-app-streaming | @chakra-ui/react | sandbox/next-app-streaming/package.json:13 |  |
| workspace dependency | next-app | @chakra-ui/react | sandbox/next-app/package.json:12 |  |
| workspace dependency | next-pages | @chakra-ui/react | sandbox/next-pages/package.json:12 |  |
| workspace dependency | panda-preset | @chakra-ui/panda-preset | sandbox/panda-preset/package.json:17 | sandbox/panda-preset/panda.config.ts:4 |
| workspace dependency | react-router-ts | @chakra-ui/react | sandbox/react-router/package.json:13 |  |
| workspace dependency | react-router-ts | @chakra-ui/cli | sandbox/react-router/package.json:27 |  |
| workspace dependency | remix-ts | @chakra-ui/react | sandbox/remix-ts/package.json:15 |  |
| workspace dependency | shadow-dom | @chakra-ui/react | sandbox/shadow-dom/package.json:15 |  |
| workspace dependency | storybook-ts | @chakra-ui/react | sandbox/storybook-ts/package.json:22 |  |
| workspace dependency | tanstack-router-ts | @chakra-ui/react | sandbox/tanstack-router/package.json:12 |  |
| workspace dependency | tanstack-router-ts | @chakra-ui/cli | sandbox/tanstack-router/package.json:21 |  |
| workspace dependency | vite-jsx | @chakra-ui/react | sandbox/vite-jsx/package.json:13 |  |
| workspace dependency | vite-ts | @chakra-ui/react | sandbox/vite-ts/package.json:11 |  |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| Chakra UI Pro API | servizio o API | packages/cli/src/utils/fetch.ts:90, apps/mcp/src/lib/fetch.ts:30 | packages/cli/src/utils/fetch.ts::fetchProBlocks, packages/cli/src/utils/fetch.ts::fetchProBlock, apps/mcp/src/lib/fetch.ts::fetchProBlocks, apps/mcp/src/lib/fetch.ts::fetchProBlock |  |
| GitHub | servizio o API | apps/www/lib/get-github-stars.ts:11, .changeset/config.json:4 | apps/www/lib/get-github-stars.ts::getGithubStars, .github/workflows/release.yml:46 | github |
| npm | servizio o API | apps/www/lib/get-npm-downloads.ts:8, .github/composite-actions/install/action.yml:14, apps/mcp/scripts/release.sh:20 | apps/www/lib/get-npm-downloads.ts::getNpmDownloads, .github/workflows/release.yml:48, apps/mcp/scripts/release.sh:32, packages/codemod/src/upgrade.ts:313 | npm |
| Discord | servizio o API | apps/www/lib/get-discord-members.ts:8 | apps/www/lib/get-discord-members.ts::getDiscordMembers | discord |
| Open Collective | servizio o API | apps/www/lib/get-sponsors.ts:38, apps/www/lib/get-sponsors.ts:197 | apps/www/lib/get-sponsors.ts::getSponsors |  |
| Ark UI types API | servizio o API | apps/www/scripts/generate-types.ts:24 | apps/www/scripts/generate-types.ts::fetchArkComponents |  |
| Plausible | servizio o API | apps/www/app/layout.tsx:88 | apps/www/app/layout.tsx:88 | plausible |
| Slack | servizio o API | scripts/slack.ts:13, apps/www/app/actions.ts:4 | scripts/slack.ts::main, apps/www/app/actions.ts::submitEnterpriseForm | slack |
| StackBlitz | servizio o API | apps/www/package.json:43 | apps/www/lib/stackblitz.ts::openInStackblitzReact |  |
| Vercel | servizio o API | apps/mcp/vercel.json:5, apps/www/lib/constants.ts:2 | apps/mcp/src/http.ts:155 | vercel |
| Github Actions | servizio o API | .github/workflows/quality.yml:3, .github/workflows/release.yml:3, .github/workflows/issue-stale.yml:2 | .github/workflows/quality.yml, .github/workflows/release.yml, .github/workflows/issue-stale.yml | github.actions |
| Renovate | servizio o API | renovate.json:2 | renovate.json | renovate |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | middleware | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | @chakra-ui/www | GET | / | apps/www/app/page.tsx::Page | apps/www/app/page.tsx:47 | export default function Page() |  |  |
| page | @chakra-ui/www | GET | /docs/[...slug] | apps/www/app/docs/[...slug]/page.tsx::Page | apps/www/app/docs/[...slug]/page.tsx:20 | export default async function Page |  |  |
| page | @chakra-ui/www | GET | /blog | apps/www/app/blog/page.tsx::BlogPage | apps/www/app/blog/page.tsx:15 | export default function BlogPage() |  |  |
| page | @chakra-ui/www | GET | /blog/[slug] | apps/www/app/blog/[slug]/page.tsx::BlogPostPage | apps/www/app/blog/[slug]/page.tsx:38 | export default async function BlogPostPage |  |  |
| page | @chakra-ui/www | GET | /guides | apps/www/app/guides/page.tsx::GuidePage | apps/www/app/guides/page.tsx:33 | export default function GuidePage() |  |  |
| page | @chakra-ui/www | GET | /guides/[slug] | apps/www/app/guides/[slug]/page.tsx::BlogPostPage | apps/www/app/guides/[slug]/page.tsx:37 | export default async function BlogPostPage |  |  |
| page | @chakra-ui/www | GET | /showcase | apps/www/app/showcase/page.tsx::ShowcasePage | apps/www/app/showcase/page.tsx:86 | export default function ShowcasePage() |  |  |
| page | @chakra-ui/www | GET | /shipped | apps/www/app/shipped/page.tsx::ShippedPage | apps/www/app/shipped/page.tsx:188 | export default function ShippedPage() |  |  |
| page | @chakra-ui/www | GET | /shipped/[slug] | apps/www/app/shipped/[slug]/page.tsx::ShippedStoryPage | apps/www/app/shipped/[slug]/page.tsx:44 | export default async function ShippedStoryPage |  |  |
| page | @chakra-ui/www | GET | /playground | apps/www/app/playground/page.tsx::Page | apps/www/app/playground/page.tsx:50 | export default async function Page() |  |  |
| page | @chakra-ui/www | GET | /props | apps/www/app/props/page.tsx::Page | apps/www/app/props/page.tsx:4 | export default function Page() |  |  |
| page | @chakra-ui/www | GET | /launch-week | apps/www/app/launch-week/page.tsx::LaunchWeekPage | apps/www/app/launch-week/page.tsx:283 | export default function LaunchWeekPage() |  |  |
| route handler | @chakra-ui/www | GET | /api/types | apps/www/app/api/types/route.ts::GET | apps/www/app/api/types/route.ts:5 | export async function GET() | apps/www/middleware.ts::middleware |  |
| route handler | @chakra-ui/www | GET | /api/types/[component] | apps/www/app/api/types/[component]/route.ts::GET | apps/www/app/api/types/[component]/route.ts:14 | export async function GET | apps/www/middleware.ts::middleware |  |
| route handler | @chakra-ui/www | GET | /api/theme | apps/www/app/api/theme/route.ts::GET | apps/www/app/api/theme/route.ts:15 | export async function GET() | apps/www/middleware.ts::middleware |  |
| route handler | @chakra-ui/www | GET | /api/theme/[...slug] | apps/www/app/api/theme/[...slug]/route.ts::GET | apps/www/app/api/theme/[...slug]/route.ts:9 | export async function GET | apps/www/middleware.ts::middleware | tokens, semantic-tokens, layer-styles, text-styles, animation-styles and per-category files of public/r/theme, with ?search= |
| route handler | @chakra-ui/www | GET | /api/example/[id] | apps/www/app/api/example/[id]/route.ts::GET | apps/www/app/api/example/[id]/route.ts:19 | export async function GET | apps/www/middleware.ts::middleware |  |
| route handler | @chakra-ui/www | GET | /api/search | apps/www/app/api/search/route.ts::GET | apps/www/app/api/search/route.ts:56 | export async function GET | apps/www/middleware.ts::middleware |  |
| route handler | @chakra-ui/www | GET | /llms.txt | apps/www/app/(llms)/llms.txt/route.ts::GET | apps/www/app/(llms)/llms.txt/route.ts:5 | export const GET |  |  |
| route handler | @chakra-ui/www | GET | /llms.txt/[...slug] | apps/www/app/(llms)/llms.txt/[...slug]/route.ts::GET | apps/www/app/(llms)/llms.txt/[...slug]/route.ts:9 | export async function GET |  | also reached by the rewrite of /docs/:path*.mdx at apps/www/next.config.mjs:13 |
| route handler | @chakra-ui/www | GET | /llms-full.txt | apps/www/app/(llms)/llms-full.txt/route.ts::GET | apps/www/app/(llms)/llms-full.txt/route.ts:6 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-components.txt | apps/www/app/(llms)/llms-components.txt/route.ts::GET | apps/www/app/(llms)/llms-components.txt/route.ts:6 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-charts.txt | apps/www/app/(llms)/llms-charts.txt/route.ts::GET | apps/www/app/(llms)/llms-charts.txt/route.ts:6 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-styling.txt | apps/www/app/(llms)/llms-styling.txt/route.ts::GET | apps/www/app/(llms)/llms-styling.txt/route.ts:5 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-theming.txt | apps/www/app/(llms)/llms-theming.txt/route.ts::GET | apps/www/app/(llms)/llms-theming.txt/route.ts:5 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-v3-migration.txt | apps/www/app/(llms)/llms-v3-migration.txt/route.ts::GET | apps/www/app/(llms)/llms-v3-migration.txt/route.ts:5 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-component | apps/www/app/(llms)/llms-component/route.ts::GET | apps/www/app/(llms)/llms-component/route.ts:6 | export async function GET() |  |  |
| route handler | @chakra-ui/www | GET | /llms-component/[component] | apps/www/app/(llms)/llms-component/[component]/route.ts::GET | apps/www/app/(llms)/llms-component/[component]/route.ts:14 | export async function GET |  |  |
| route handler | @chakra-ui/www | GET | /og | apps/www/app/og/route.tsx::GET | apps/www/app/og/route.tsx:11 | export async function GET |  | edge runtime |
| static file | @chakra-ui/www | GET | /r/examples/[component].json | apps/www/public/r/examples | apps/www/public/r/examples/blockquote.json:1 | { |  |  |
| static file | @chakra-ui/www | GET | /compositions/[id].json | apps/www/public/compositions | apps/www/public/compositions/blockquote.json:1 | { |  |  |
|  | @chakra-ui/react-mcp | POST | /mcp | apps/mcp/src/http.ts:19 | apps/mcp/src/http.ts:19 |  |  | Streamable HTTP: an initialize request without mcp-session-id opens a session |
|  | @chakra-ui/react-mcp | GET | /mcp | apps/mcp/src/http.ts::handleSessionRequest | apps/mcp/src/http.ts:91 |  |  |  |
|  | @chakra-ui/react-mcp | DELETE | /mcp | apps/mcp/src/http.ts::handleSessionRequest | apps/mcp/src/http.ts:92 |  |  |  |
|  | @chakra-ui/react-mcp | GET | /sse | apps/mcp/src/http.ts:95 | apps/mcp/src/http.ts:95 |  |  | legacy SSE transport |
|  | @chakra-ui/react-mcp | POST | /messages | apps/mcp/src/http.ts:110 | apps/mcp/src/http.ts:110 |  |  | legacy SSE messages, ?sessionId= |
|  | @chakra-ui/react-mcp | GET | / | apps/mcp/src/http.ts:122 | apps/mcp/src/http.ts:122 |  |  |  |
|  | @chakra-ui/react-mcp | GET | /health | apps/mcp/src/http.ts:137 | apps/mcp/src/http.ts:137 |  |  |  |

### page

| module | declared_in | template | route | title | layout | rendered_by |
| --- | --- | --- | --- | --- | --- | --- |
| @chakra-ui/www |  | apps/www/app/page.tsx | / | Chakra UI | apps/www/app/layout.tsx | apps/www/app/page.tsx::Page |
| @chakra-ui/www |  | apps/www/app/docs/[...slug]/page.tsx | /docs/[...slug] | the document's title | apps/www/app/docs/layout.tsx | apps/www/app/docs/[...slug]/page.tsx::Page |
| @chakra-ui/www |  | apps/www/app/blog/page.tsx | /blog | Blog | apps/www/app/blog/layout.tsx | apps/www/app/blog/page.tsx::BlogPage |
| @chakra-ui/www |  | apps/www/app/guides/page.tsx | /guides | Guides | apps/www/app/guides/layout.tsx | apps/www/app/guides/page.tsx::GuidePage |
| @chakra-ui/www |  | apps/www/app/showcase/page.tsx | /showcase | Showcase | apps/www/app/showcase/layout.tsx | apps/www/app/showcase/page.tsx::ShowcasePage |
| @chakra-ui/www |  | apps/www/app/shipped/page.tsx | /shipped | Shipped | apps/www/app/shipped/layout.tsx | apps/www/app/shipped/page.tsx::ShippedPage |
| @chakra-ui/www |  | apps/www/app/playground/page.tsx | /playground | Playground | apps/www/app/playground/layout.tsx | apps/www/app/playground/page.tsx::Page |
| sandbox-iframe |  | sandbox/iframe/index.html | / |  |  | sandbox/iframe/src/App.tsx |
| shadow-dom |  | sandbox/shadow-dom/index.html | / |  |  | sandbox/shadow-dom/src/App.tsx |
| vite-ts |  | sandbox/vite-ts/index.html | / |  |  | sandbox/vite-ts/src/App.tsx |
| vite-jsx |  | sandbox/vite-jsx/index.html | / |  |  | sandbox/vite-jsx/src/App.jsx |
| panda-preset |  | sandbox/panda-preset/index.html | / |  |  | sandbox/panda-preset/src/App.tsx |
| next-app |  | sandbox/next-app/app/page.tsx | / |  |  |  |
| next-app |  | sandbox/next-app/app/dialog-repro/page.tsx | /dialog-repro |  |  |  |
| next-app-streaming |  | sandbox/next-app-streaming/app/page.tsx | / |  |  |  |
| next-app-streaming |  | sandbox/next-app-streaming/app/stream/page.tsx | /stream |  |  |  |
| next-pages |  | sandbox/next-pages/pages/index.tsx | / |  |  |  |
| remix-ts |  | sandbox/remix-ts/app/routes/_index.tsx | / |  |  |  |
| react-router-ts | sandbox/react-router/app/routes.ts | sandbox/react-router/app/routes/home.tsx | / |  |  |  |
| tanstack-router-ts |  | sandbox/tanstack-router/src/routes/index.tsx | / |  |  |  |
| tanstack-router-ts |  | sandbox/tanstack-router/src/routes/about.tsx | /about |  |  |  |
| chakra-ui |  | packages/react/__stories__ | Storybook stories |  |  | .storybook/main.ts:4 |
| storybook-ts |  | sandbox/storybook-ts/stories/button.stories.tsx | Storybook stories |  |  |  |

### action

| name | kind | module | symbol | at | note |
| --- | --- | --- | --- | --- | --- |
| typegen <source> | cli command | @chakra-ui/cli | packages/cli/src/commands/typegen.ts::TypegenCommand | packages/cli/src/commands/typegen.ts:41 |  |
| snippet add / snippet list | cli command | @chakra-ui/cli | packages/cli/src/commands/snippet.ts::SnippetCommand | packages/cli/src/commands/snippet.ts:27 |  |
| blocks add / blocks list | cli command | @chakra-ui/cli | packages/cli/src/commands/blocks.ts::BlocksCommand | packages/cli/src/commands/blocks.ts:52 |  |
| eject | cli command | @chakra-ui/cli | packages/cli/src/commands/eject.ts::EjectCommand | packages/cli/src/commands/eject.ts:23 |  |
| component list / props / example | cli command | @chakra-ui/cli | packages/cli/src/commands/component.ts::ComponentCommand | packages/cli/src/commands/component.ts:13 |  |
| theme | cli command | @chakra-ui/cli | packages/cli/src/commands/theme.ts::ThemeCommand | packages/cli/src/commands/theme.ts:17 |  |
| docs <query> | cli command | @chakra-ui/cli | packages/cli/src/commands/docs.ts::DocsCommand | packages/cli/src/commands/docs.ts:9 |  |
| upgrade [revision] | cli command | @chakra-ui/codemod | packages/codemod/src/upgrade.ts::upgrade | packages/codemod/src/index.ts:22 |  |
| list | cli command | @chakra-ui/codemod | packages/codemod/src/index.ts::run | packages/codemod/src/index.ts:41 |  |
| transform <transform> <path> | cli command | @chakra-ui/codemod | packages/codemod/src/run-transform.ts::runTransform | packages/codemod/src/index.ts:53 |  |
| list_components | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/list-components.ts::listComponentsTool | apps/mcp/src/tools/list-components.ts:5 |  |
| get_component_props | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/get-component-props.ts::getComponentPropsTool | apps/mcp/src/tools/get-component-props.ts:6 |  |
| get_component_example | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/get-component-example.ts::getComponentExampleTool | apps/mcp/src/tools/get-component-example.ts:6 |  |
| get_theme | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/get-theme.ts::getThemeTool | apps/mcp/src/tools/get-theme.ts:5 |  |
| customize_theme | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/customize-theme.ts::customizeThemeTool | apps/mcp/src/tools/customize-theme.ts:184 |  |
| search_docs | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/search-docs.ts::searchDocsTool | apps/mcp/src/tools/search-docs.ts:6 |  |
| installation | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/installation.ts::installationTool | apps/mcp/src/tools/installation.ts:204 |  |
| v2_to_v3_code_review | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/v2-to-v3-migration.ts::v2ToV3MigrationTool | apps/mcp/src/tools/v2-to-v3-migration.ts:1040 |  |
| list_component_templates | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/list-component-templates.ts::listComponentTemplatesTool | apps/mcp/src/tools/list-component-templates.ts:5 | disabled without an API key |
| get_component_templates | mcp tool | @chakra-ui/react-mcp | apps/mcp/src/tools/get-component-templates.ts::getComponentTemplatesTool | apps/mcp/src/tools/get-component-templates.ts:9 | disabled without an API key |
| submitEnterpriseForm | server action | @chakra-ui/www | apps/www/app/actions.ts::submitEnterpriseForm | apps/www/app/actions.ts:11 | not imported by any file at this commit |
| Open in StackBlitz | ui control | @chakra-ui/www | apps/www/components/stackblitz-button.tsx::StackblitzButton | apps/www/components/stackblitz-button.tsx:10 |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| @chakra-ui/cli | packages/cli/bin/index.js | packages/cli/bin/index.js:2 | bin chakra: imports dist/esm/index.js and calls run(); needs a build first |
| @chakra-ui/codemod | packages/codemod/bin/index.js | packages/codemod/bin/index.js:2 | bin chakra-codemod: imports dist/esm/index.js; needs a build first |
| @chakra-ui/react-mcp | apps/mcp/src/stdio.ts::main | apps/mcp/src/stdio.ts:6 | bin chakra-ui-mcp = dist/stdio.js built by tsup |
| @chakra-ui/react-mcp | apps/mcp/src/http.ts | apps/mcp/src/http.ts:149 | tsx --watch src/http.ts (serve) listens on PORT or 3000 outside production; tsup builds it to api/index.js for Vercel |
| chakra-ui | scripts/build/main.ts::main | scripts/build/main.ts:4 | tsx ../../scripts/build/main.ts from each published package (build, build:fast, dev) |
| chakra-ui | scripts/slack.ts::main | scripts/slack.ts:12 | pnpm slack after a publish |

### scheduled

| module | what | cron | at |
| --- | --- | --- | --- |
| chakra-ui | close stale issues and pull requests | 0 1 * * * | .github/workflows/issue-stale.yml:5 |

### event

| module | what | at |
| --- | --- | --- |
| chakra-ui | push or pull request to main runs the quality workflow | .github/workflows/quality.yml:4 |
| chakra-ui | push to main under packages/ or .changeset/ runs the release workflow | .github/workflows/release.yml:4 |
| chakra-ui | git pre-commit and commit-msg hooks | .husky/pre-commit:1 |

### test

| module | runner | at | files | pattern | configured_in | note |
| --- | --- | --- | --- | --- | --- | --- |
| chakra-ui | vitest | vite.config.ts:18 | 91 | **/*test.{ts,tsx} | vite.config.ts | runs packages/react/__tests__ (37), packages/cli/__tests__ (3) and packages/codemod/__tests__ (51) in jsdom |
| @chakra-ui/react | vitest | packages/react/__tests__/system.test.ts:3 | 37 | packages/react/__tests__/*test.{ts,tsx} | vite.config.ts |  |
| @chakra-ui/react | vitest bench | packages/react/__tests__/token-cloning.bench.ts | 4 | **/*.bench.{ts,tsx} | vite.config.ts |  |
| @chakra-ui/cli | vitest | packages/cli/__tests__/io.test.ts | 3 | **/__tests__/**/*.test.{ts,tsx} | packages/cli/vitest.config.ts |  |
| @chakra-ui/codemod | vitest | packages/codemod/__tests__/accordion.test.ts | 51 | **/__tests__/**/*.test.{ts,tsx} | packages/codemod/vitest.config.ts |  |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @chakra-ui/www | GET | /api/types | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:102 | apps/www/app/api/types/route.ts::GET | CHAKRA_DOCS_URL |  |
| @chakra-ui/www | GET | /api/types/[component] | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:113 | apps/www/app/api/types/[component]/route.ts::GET | CHAKRA_DOCS_URL |  |
| @chakra-ui/www | GET | /r/examples/[component].json | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:126 | apps/www/public/r/examples | CHAKRA_DOCS_URL | a static file of public/, not a route handler |
| @chakra-ui/www | GET | /api/theme | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:137 | apps/www/app/api/theme/route.ts::GET | CHAKRA_DOCS_URL |  |
| @chakra-ui/www | GET | /api/search | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:147 | apps/www/app/api/search/route.ts::GET | CHAKRA_DOCS_URL |  |
| @chakra-ui/www | GET | /compositions/index.json | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:72 | apps/www/public/compositions/index.json | REGISTRY_URL | static file; the default REGISTRY_URL is https://chakra-v3-docs.vercel.app |
| @chakra-ui/www | GET | /compositions/[id].json | @chakra-ui/cli | packages/cli/src/utils/fetch.ts:79 | apps/www/public/compositions | REGISTRY_URL |  |
| @chakra-ui/www | GET | /api/types | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:82 | apps/www/app/api/types/route.ts::GET | https://chakra-ui.com | the base URL is hard-coded at apps/mcp/src/lib/fetch.ts:29 |
| @chakra-ui/www | GET | /api/types/[component] | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:93 | apps/www/app/api/types/[component]/route.ts::GET | https://chakra-ui.com |  |
| @chakra-ui/www | GET | /r/examples/[component].json | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:104 | apps/www/public/r/examples | https://chakra-ui.com |  |
| @chakra-ui/www | GET | /api/theme | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:174 | apps/www/app/api/theme/route.ts::GET | https://chakra-ui.com |  |
| @chakra-ui/www | GET | /api/theme/[...slug] | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:182 | apps/www/app/api/theme/[...slug]/route.ts::GET | https://chakra-ui.com | /api/theme/tokens |
| @chakra-ui/www | GET | /api/search | @chakra-ui/react-mcp | apps/mcp/src/lib/fetch.ts:201 | apps/www/app/api/search/route.ts::GET | https://chakra-ui.com |  |
| @chakra-ui/www | GET | /api/example/[id] | @chakra-ui/www | apps/www/lib/stackblitz.ts:154 | apps/www/app/api/example/[id]/route.ts::GET | BASE_URL |  |
| @chakra-ui/www | GET | /compositions/[id].json | @chakra-ui/www | apps/www/lib/stackblitz.ts:147 | apps/www/public/compositions | BASE_URL |  |

## 11. Calls to external services

| to | what | caller | note |
| --- | --- | --- | --- |
| Chakra UI Pro API | GET /api/blocks: the block catalogue | packages/cli/src/utils/fetch.ts:90 |  |
| Chakra UI Pro API | GET /api/blocks/{category}/{id} with the x-api-key header | packages/cli/src/utils/fetch.ts:162 |  |
| Chakra UI Pro API | GET /api/blocks | apps/mcp/src/lib/fetch.ts:115 |  |
| Chakra UI Pro API | GET /api/blocks/{category}/{id} with the key given to the server | apps/mcp/src/lib/fetch.ts:134 |  |
| github | repos.get of chakra-ui/chakra-ui through Octokit, authenticated by GITHUB_TOKEN when set | apps/www/lib/get-github-stars.ts:11 |  |
| npm | last-month downloads of @chakra-ui/react | apps/www/lib/get-npm-downloads.ts:7 |  |
| discord | invite chakra-ui with counts | apps/www/lib/get-discord-members.ts:7 |  |
| Open Collective | GraphQL query of the collective's backers | apps/www/lib/get-sponsors.ts:38 |  |
| Open Collective | members/all.json of the collective | apps/www/lib/get-sponsors.ts:196 |  |
| plausible | tracking script loaded by the browser in production | apps/www/app/layout.tsx:88 |  |
| StackBlitz | sdk.openProject with a generated Vite project | apps/www/lib/stackblitz.ts:237 |  |
| slack | POST of the enterprise form to SLACK_ENTERPRISE_WEBHOOK_URL (unused server action) | apps/www/app/actions.ts:26 |  |
| slack | POST of the released version to SLACK_WEBHOOK_URL | scripts/slack.ts:21 |  |
| npm | spawns the project's package manager to add, remove and execute packages | packages/codemod/src/upgrade.ts:313 |  |
| npm | changeset publish of the @chakra-ui packages | .github/workflows/release.yml:48 |  |
| npm | release-it publishes @chakra-ui/react-mcp and creates a GitHub release | apps/mcp/scripts/release.sh:32 | cannot run at this commit: the script passes --config ../release-it.json from apps/mcp, and apps/release-it.json does not exist (the file is apps/mcp/release-it.json) |
| Ark UI types API | GET /api/types/react and /api/types/react/{component}: the Ark UI prop types merged into public/r/types | apps/www/scripts/generate-types.ts:24 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| fs/apps/www/public/r/types | committed JSON files, one per component and an index | apps/www/scripts/generate-types.ts:294 | filesystem | apps/www/scripts/generate-types.ts:381, apps/www/scripts/generate-types.ts:221 | apps/www/lib/read-public-file.ts::readTypesFile |
| fs/apps/www/public/r/examples | committed JSON files of examples per component | apps/www/scripts/generate-examples.ts:21 | filesystem | apps/www/scripts/generate-examples.ts:22 | apps/www/lib/read-public-file.ts::readExampleFile |
| fs/apps/www/public/r/theme | committed JSON files of the theme specification | apps/www/scripts/generate-theme.ts:16 | filesystem | apps/www/scripts/generate-theme.ts:65 | apps/www/app/api/theme/route.ts::readThemeFile, apps/www/app/api/theme/[...slug]/route.ts:93 |
| fs/apps/www/public/compositions | committed JSON files of the snippets, served statically | apps/www/scripts/composition.ts:128 | filesystem | apps/www/scripts/composition.ts:132 | packages/cli/src/utils/fetch.ts::fetchCompositions, packages/cli/src/utils/fetch.ts::fetchComposition, apps/www/lib/stackblitz.ts:147 |
| fs/packages/react/src/styled-system/generated | committed generated TypeScript typings | packages/cli/src/commands/typegen.ts:29, package.json:16 | filesystem | packages/cli/src/commands/typegen.ts:103 | packages/react/src/styled-system/css.types.ts:2, packages/react/src/styled-system/index.ts:49 |
| fs/apps/www/.velite | generated, git-ignored module of compiled content collections | apps/www/velite.config.ts:191, .gitignore:105 | filesystem | apps/www/next.config.mjs:49 | apps/www/app/docs/[...slug]/page.tsx:14, apps/www/app/blog/page.tsx:1, apps/www/app/(llms)/llms-full.txt/route.ts:1, apps/www/app/showcase/page.tsx:17 |
| memory/mcp/transports | in-process map of open MCP sessions by session id | apps/mcp/src/http.ts:13 | altro | apps/mcp/src/http.ts:34, apps/mcp/src/http.ts:99 | apps/mcp/src/http.ts:25, apps/mcp/src/http.ts:112 |
| fs/project/chakra-codemod-report.md | report written in the migrated project | packages/codemod/src/upgrade.ts:463 | filesystem | packages/codemod/src/upgrade.ts:464 |  |
| emotion/cache | Emotion style cache and the document's style sheet | packages/react/src/styled-system/factory.tsx:16 | altro | packages/react/src/styled-system/factory.tsx:57 | packages/react/src/styled-system/factory.tsx:180 |

## 13. Configuration

| kind | declared_in | key | reads | default | secret |
| --- | --- | --- | --- | --- | --- |
|  | packages/cli/src/utils/schema.ts:34 | REGISTRY_URL | packages/cli/src/utils/fetch.ts:72 | https://chakra-v3-docs.vercel.app |  |
|  | packages/cli/src/utils/schema.ts:36 | CHAKRA_DOCS_URL | packages/cli/src/utils/fetch.ts:48 | https://chakra-ui.com |  |
|  | packages/cli/src/utils/schema.ts:37 | HTTPS_PROXY | packages/cli/src/utils/fetch.ts:36 |  |  |
|  | packages/cli/src/commands/blocks.ts:43 | CHAKRA_UI_PRO_API_KEY | packages/cli/src/commands/blocks.ts:43 |  | yes |
|  | package.json:16 | LOCAL | packages/cli/src/commands/typegen.ts:23, packages/cli/src/utils/io.ts:162 |  |  |
|  | packages/cli/src/commands/typegen.ts:67 | DEBUG | packages/cli/src/commands/typegen.ts:67 |  |  |
|  | apps/mcp/src/stdio.ts:8 | CHAKRA_PRO_API_KEY | apps/mcp/src/stdio.ts:8 |  | yes |
|  | apps/mcp/src/http.ts:145 | PORT | apps/mcp/src/http.ts:145 | 3000 |  |
|  | apps/mcp/src/http.ts:148 | NODE_ENV | apps/mcp/src/http.ts:148, apps/www/app/layout.tsx:86, packages/react/src/styled-system/factory.tsx:95 |  |  |
|  | apps/www/lib/get-github-stars.ts:4 | GITHUB_TOKEN | apps/www/lib/get-github-stars.ts:4 |  | yes |
|  | apps/www/app/actions.ts:4 | SLACK_ENTERPRISE_WEBHOOK_URL | apps/www/app/actions.ts:4 |  | yes |
|  | apps/www/lib/constants.ts:9 | NEXT_PUBLIC_URL | apps/www/lib/constants.ts:9 | http://localhost:3000 |  |
|  | apps/www/lib/constants.ts:2 | NEXT_PUBLIC_VERCEL_ENV | apps/www/lib/constants.ts:2 |  |  |
|  | apps/www/lib/constants.ts:3 | NEXT_PUBLIC_VERCEL_PROJECT_PRODUCTION_URL | apps/www/lib/constants.ts:3 |  |  |
|  | apps/www/lib/constants.ts:4 | NEXT_PUBLIC_VERCEL_URL | apps/www/lib/constants.ts:4 |  |  |
|  | apps/www/next.config.mjs:47 | VELITE_STARTED | apps/www/next.config.mjs:46 |  |  |
|  | .github/workflows/release.yml:60 | SLACK_WEBHOOK_URL | scripts/slack.ts:13 |  | yes |
|  | .github/workflows/release.yml:53 | NPM_TOKEN | apps/mcp/scripts/release.sh:13 |  | yes |
|  | .github/workflows/release.yml:52 | NODE_AUTH_TOKEN | .github/composite-actions/install/action.yml:14 |  | yes |
|  | sandbox/next-app-streaming/package.json:7 | USE_EMOTION_REGISTRY | sandbox/next-app-streaming/app/layout.tsx:7 |  |  |
| HTTP header of the MCP HTTP endpoints, forwarded to the Pro tools | apps/mcp/src/http.ts:21 | x-api-key | apps/mcp/src/http.ts:21, apps/mcp/src/http.ts:97 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | targets | shell | before | also_in | runner | scope | port | port_in | surface | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | chakra-ui |  |  | . | pnpm, install | ci | dichiarato | .github/composite-actions/install/action.yml:25 | run: pnpm install | Installs every workspace member from pnpm-lock.yaml; the root prepare script then installs the husky hooks. | `{"tools": [{"name": "pnpm", "at": ".github/composite-actions/install/action.yml:8"}, {"name": "node from .nvmrc", "at": ".github/composite-actions/install/action.yml:13"}]}` | every job of quality.yml and release.yml runs it through the composite action | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | chakra-ui |  |  | . | husky | project | dichiarato | package.json:12 | "prepare": "husky" | Installs the git hooks; runs by itself after pnpm install. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | chakra-ui |  |  | . | chakra, typegen, packages/react/src/preset.ts | project | dichiarato | package.json:15 | "build:tokens": "chakra typegen packages/react/src/preset.ts" | Generates the token and recipe typings of the default theme into the built @chakra-ui/react types; also run as postbuild. | `{"commands": [{"name": "pnpm build (the chakra bin imports packages/cli/dist)", "at": "packages/cli/bin/index.js:2"}]}` | postbuild at package.json:20 runs it after pnpm build | not measured | @chakra-ui/react |  |  |  |  |  |  |  |  |  |
| prepares | chakra-ui |  |  | . | cross-env, LOCAL=1, chakra, typegen, packages/react/src/preset.ts | project | dichiarato | package.json:16 | cross-env LOCAL=1 chakra typegen | Regenerates the committed packages/react/src/styled-system/generated typings. | `{"env": [{"name": "LOCAL", "at": "packages/cli/src/commands/typegen.ts:23"}], "commands": [{"name": "pnpm build:fast", "at": "packages/cli/bin/index.js:2"}]}` |  | not measured | @chakra-ui/react |  |  |  |  |  |  |  |  |  |
| prepares | chakra-ui |  |  | . | pnpm, www, generate:types | project | dichiarato | package.json:21 | "typedocs": "pnpm www generate:types" | Regenerates the component types registry of the docs site. |  |  | not measured | @chakra-ui/www |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/react |  |  | packages/react | tsx, scripts/typedocs.ts | project | dichiarato | packages/react/package.json:68 | "typedocs": "tsx scripts/typedocs.ts" | Extracts prop documentation from the component sources. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/panda-preset |  |  | packages/panda-preset | chakra, eject, --outdir=src | project | dichiarato | packages/panda-preset/package.json:35 | "theme:eject": "chakra eject --outdir=src" | Ejects the default Chakra theme into the preset's src. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/panda-preset |  |  | packages/panda-preset | tsx, scripts/sync.ts | project | dichiarato | packages/panda-preset/package.json:36 | "theme:sync": "tsx scripts/sync.ts" | Adapts the ejected theme to Panda CSS. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/panda-preset |  |  | packages/panda-preset | pnpm, clean, &&, pnpm, theme | project | dichiarato | packages/panda-preset/package.json:41 | "prebuild": "pnpm clean && pnpm theme" | Before every build: cleans and regenerates the preset theme (theme = theme:eject then theme:sync, line 37). |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  |  | apps/www | pnpm, generate:composition, &&, pnpm, generate:examples, &&, pnpm, build:react, &&, pnpm, generate:theme | project | dichiarato | apps/www/package.json:19 | "prebuild": "pnpm generate:composition && pnpm generate:examples && pnpm build:react && pnpm generate:theme" | Before next build: regenerates public/compositions and public/r, and builds @chakra-ui/react. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  | apps/www/package.json:19 | apps/www | pnpm, tsx, scripts/composition.ts | project | dichiarato | apps/www/package.json:11 | "generate:composition": "pnpm tsx scripts/composition.ts" | Writes public/compositions from apps/compositions/src/ui. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  | apps/www/package.json:19 | apps/www | pnpm, tsx, scripts/generate-examples.ts | project | dichiarato | apps/www/package.json:12 | "generate:examples": "pnpm tsx scripts/generate-examples.ts" | Writes public/r/examples from the compositions examples. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  |  | apps/www | pnpm, tsx, scripts/generate-types.ts | project | dichiarato | apps/www/package.json:14 | "generate:types": "pnpm tsx scripts/generate-types.ts" | Writes public/r/types from the component sources of packages/react. |  |  | not measured |  |  | `[{"root": "apps/www", "argv": ["pnpm", "build:react"], "declared_in": "apps/www/package.json:13"}]` |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  | apps/www/package.json:19 | apps/www | pnpm, tsx, scripts/generate-theme.ts | project | dichiarato | apps/www/package.json:17 | "generate:theme": "pnpm tsx scripts/generate-theme.ts" | Writes public/r/theme from the default system. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  |  | apps/www | pnpm, tsx, scripts/generate-icon.ts | project | dichiarato | apps/www/package.json:15 | "generate:icon": "pnpm tsx scripts/generate-icon.ts" | Generates icon components for the site. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | @chakra-ui/www |  |  | apps/www | cd, ../../, &&, pnpm, react, build:fast | project | dichiarato | apps/www/package.json:18 | "build:react": "cd ../../ && pnpm react build:fast" | Builds @chakra-ui/react without declarations; predev and prebuild run it. |  | predev at apps/www/package.json:7 runs it before next dev | not measured | @chakra-ui/react | yes |  |  |  |  |  |  |  |  |
| builds | chakra-ui |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/quality.yml:23 | run: pnpm build | Builds every published package, then postbuild regenerates the token typings. |  |  | not measured |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/composite-actions/install/action.yml:25"}]` | .github/workflows/release.yml:42 |  |  |  |  |  |  |
| builds | chakra-ui |  |  | . | pnpm, --filter=./packages/*, build | project | dichiarato | package.json:17 | "build": "pnpm --filter=./packages/* build" | Runs the build script of every package under packages/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | chakra-ui |  |  | . | pnpm, --filter=./packages/*, build:fast | project | dichiarato | package.json:18 | "build:fast": "pnpm --filter=./packages/* build:fast" | Builds every package without type declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | chakra-ui |  |  | . | pnpm, --recursive, --parallel, --filter=./packages/*, dev | project | dichiarato | package.json:19 | "dev": "pnpm --recursive --parallel --filter=./packages/* dev" | Rebuilds every package on change (watch mode); it does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | chakra-ui | Storybook |  | . | pnpm, build:fast, &&, storybook, build | project | dichiarato | package.json:35 | "build:storybook": "pnpm build:fast && storybook build" | Builds the packages, then the static Storybook into storybook-static. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/react |  |  | packages/react | tsx, ../../scripts/build/main.ts, --dts | project | dichiarato | packages/react/package.json:65 | "build": "tsx ../../scripts/build/main.ts --dts" | Rollup ESM and CJS bundles plus declarations into dist. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/react |  |  | packages/react | tsx, ../../scripts/build/main.ts | project | dichiarato | packages/react/package.json:64 | "build:fast": "tsx ../../scripts/build/main.ts" | Rollup bundles without declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/react |  |  | packages/react | pnpm, build:fast, --watch | project | dichiarato | packages/react/package.json:66 | "dev": "pnpm build:fast --watch" | Rebuilds on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/charts |  |  | packages/charts | tsx, ../../scripts/build/main.ts, --dts | project | dichiarato | packages/charts/package.json:36 | "build": "tsx ../../scripts/build/main.ts --dts" | Rollup bundles plus declarations into dist. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/charts |  |  | packages/charts | tsx, ../../scripts/build/main.ts | project | dichiarato | packages/charts/package.json:35 | "build:fast": "tsx ../../scripts/build/main.ts" | Rollup bundles without declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/charts |  |  | packages/charts | pnpm, build:fast, --watch | project | dichiarato | packages/charts/package.json:37 | "dev": "pnpm build:fast --watch" | Rebuilds on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/cli |  |  | packages/cli | tsx, ../../scripts/build/main.ts, --dts | project | dichiarato | packages/cli/package.json:44 | "build": "tsx ../../scripts/build/main.ts --dts" | Bundles the CLI into dist, which bin/index.js imports. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/cli |  |  | packages/cli | tsx, ../../scripts/build/main.ts | project | dichiarato | packages/cli/package.json:43 | "build:fast": "tsx ../../scripts/build/main.ts" | Bundles the CLI without declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/cli |  |  | packages/cli | pnpm, build:fast, --watch | project | dichiarato | packages/cli/package.json:45 | "dev": "pnpm build:fast --watch" | Rebuilds on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/codemod |  |  | packages/codemod | tsx, ../../scripts/build/main.ts, --dts | project | dichiarato | packages/codemod/package.json:44 | "build": "tsx ../../scripts/build/main.ts --dts" | Bundles the codemod into dist, which bin/index.js imports. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/codemod |  |  | packages/codemod | tsx, ../../scripts/build/main.ts | project | dichiarato | packages/codemod/package.json:43 | "build:fast": "tsx ../../scripts/build/main.ts" | Bundles the codemod without declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/codemod |  |  | packages/codemod | pnpm, build:fast, --watch | project | dichiarato | packages/codemod/package.json:45 | "dev": "pnpm build:fast --watch" | Rebuilds on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/panda-preset |  |  | packages/panda-preset | tsx, ../../scripts/build/main.ts, --dts | project | dichiarato | packages/panda-preset/package.json:42 | "build": "tsx ../../scripts/build/main.ts --dts" | Regenerates the theme (prebuild), then bundles the preset with declarations. |  |  | not measured |  |  | `[{"root": "packages/panda-preset", "argv": ["pnpm", "clean", "&&", "pnpm", "theme"], "declared_in": "packages/panda-preset/package.json:41"}]` |  |  |  |  |  |  |  |
| builds | @chakra-ui/panda-preset |  |  | packages/panda-preset | tsx, ../../scripts/build/main.ts | project | dichiarato | packages/panda-preset/package.json:40 | "build:fast": "tsx ../../scripts/build/main.ts" | Bundles the preset without declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/panda-preset |  |  | packages/panda-preset | pnpm, build:fast, --watch | project | dichiarato | packages/panda-preset/package.json:43 | "dev": "pnpm build:fast --watch" | Rebuilds on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/www | Documentation site |  | apps/www | next, build | project | dichiarato | apps/www/package.json:8 | "build": "next build" | Compiles the content with Velite and builds the Next.js site. |  | next.config.mjs:46-49 runs the Velite build when argv holds build; typescript.ignoreBuildErrors is true | not measured |  |  | `[{"root": "apps/www", "argv": ["pnpm", "generate:composition", "&&", "pnpm", "generate:examples", "&&", "pnpm", "build:react", "&&", "pnpm", "generate:theme"], "declared_in": "apps/www/package.json:19"}]` |  |  |  |  |  |  |  |
| builds | @chakra-ui/react-mcp |  |  | apps/mcp | tsup, &&, chmod, 755, dist/stdio.js | project | dichiarato | apps/mcp/package.json:21 | "build": "tsup && chmod 755 dist/stdio.js" | Builds dist/stdio.js and api/index.js (tsup.config.ts) and makes the binary executable. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | @chakra-ui/react-mcp |  |  | apps/mcp | tsup, --watch | project | dichiarato | apps/mcp/package.json:22 | "dev": "tsup --watch" | Rebuilds the MCP server on change; does not end. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | sandbox-iframe | Iframe sandbox |  | sandbox/iframe | tsc, -b, &&, vite, build | project | dichiarato | sandbox/iframe/package.json:8 | "build": "tsc -b && vite build" | Type-checks and builds the sandbox. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | next-app-streaming | Next.js streaming sandbox |  | sandbox/next-app-streaming | next, build, --webpack | project | dichiarato | sandbox/next-app-streaming/package.json:8 | "build": "next build --webpack" | Builds the sandbox with webpack. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | next-app | Next.js App Router sandbox |  | sandbox/next-app | next, build | project | dichiarato | sandbox/next-app/package.json:7 | "build": "next build" | Builds the sandbox. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | next-pages | Next.js Pages Router sandbox |  | sandbox/next-pages | next, build | project | dichiarato | sandbox/next-pages/package.json:7 | "build": "next build" | Builds the sandbox. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | panda-preset | Panda preset sandbox |  | sandbox/panda-preset | tsc, -b, &&, vite, build | project | dichiarato | sandbox/panda-preset/package.json:8 | "build": "tsc -b && vite build" | Type-checks and builds the sandbox. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | react-router-ts | React Router sandbox |  | sandbox/react-router | react-router, build | project | dichiarato | sandbox/react-router/package.json:7 | "build": "react-router build" | Builds the client and the server bundle into build/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | remix-ts | Remix sandbox |  | sandbox/remix-ts | remix, vite:build | project | dichiarato | sandbox/remix-ts/package.json:8 | "build": "remix vite:build" | Builds the client and the server bundle into build/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | shadow-dom | Shadow DOM sandbox |  | sandbox/shadow-dom | tsc, -b, &&, vite, build | project | dichiarato | sandbox/shadow-dom/package.json:8 | "build": "tsc -b && vite build" | Type-checks and builds the sandbox. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | storybook-ts | Storybook sandbox |  | sandbox/storybook-ts | storybook, build | project | dichiarato | sandbox/storybook-ts/package.json:9 | "build": "storybook build" | Builds the static Storybook. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | tanstack-router-ts | TanStack Router sandbox |  | sandbox/tanstack-router | tsc, &&, vite, build | project | dichiarato | sandbox/tanstack-router/package.json:8 | "build": "tsc && vite build" | Type-checks and builds the sandbox. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| builds | vite-jsx | Vite JSX sandbox |  | sandbox/vite-jsx | vite, build | project | dichiarato | sandbox/vite-jsx/package.json:8 | "build": "vite build" | Builds the sandbox. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | vite-ts | Vite TypeScript sandbox |  | sandbox/vite-ts | tsc, &&, vite, build | project | dichiarato | sandbox/vite-ts/package.json:7 | "build": "tsc && vite build" | Type-checks and builds the sandbox. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| tests | chakra-ui |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/quality.yml:36 | run: pnpm test | Runs every *test.ts(x) of the repository with the root Vitest configuration in jsdom. |  | covers packages/react/__tests__, packages/cli/__tests__ and packages/codemod/__tests__ | not measured | @chakra-ui/react, @chakra-ui/cli, @chakra-ui/codemod |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/composite-actions/install/action.yml:25"}]` | .github/workflows/release.yml:26 | vitest | unit |  |  |  |  |
| tests | chakra-ui |  |  | . | vitest | project | dichiarato | package.json:23 | "test": "vitest" | The root test script; watch is off in vite.config.ts, so it runs once. |  |  | not measured | @chakra-ui/react, @chakra-ui/cli, @chakra-ui/codemod |  |  |  | vitest | unit |  |  |  |  |
| tests | @chakra-ui/cli |  |  | packages/cli | vitest | project | dichiarato | packages/cli/vitest.config.ts:6 | "**/__tests__/**/*.test.{ts,tsx}" | Runs the CLI tests in node with the package's own Vitest configuration. |  | the package has no test script: the command is Vitest's own for its configuration; without CI it starts in watch mode | not measured |  |  |  |  | vitest | unit |  |  |  |  |
| tests | @chakra-ui/codemod |  |  | packages/codemod | vitest, run | project | dichiarato | packages/codemod/package.json:47 | "test": "vitest run" | Runs the 51 transform tests once in node. |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |
| tests | @chakra-ui/codemod |  |  | packages/codemod | vitest | project | dichiarato | packages/codemod/package.json:48 | "test:watch": "vitest" | Runs the transform tests in watch mode; does not end. |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |
| starts | chakra-ui | Storybook |  | . | storybook, dev, -p, 6006 | project | dichiarato | package.json:34 | "storybook": "storybook dev -p 6006" | Starts the library Storybook on the package sources. |  |  | not measured | @chakra-ui/react, @chakra-ui/compositions |  |  |  |  |  | 6006 | package.json:34 | web |  |
| starts | chakra-ui | Storybook |  | . | pnpx, serve, storybook-static | project | dichiarato | package.json:36 | "serve:storybook": "pnpx serve storybook-static" | Serves the built static Storybook. | `{"commands": [{"name": "pnpm build:storybook", "at": "package.json:35"}]}` |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | @chakra-ui/www | Documentation site |  | apps/www | next, dev | project | dichiarato | apps/www/package.json:6 | "dev": "next dev" | Starts the docs site in development; Velite watches the content. |  | run as pnpm dev so that predev builds @chakra-ui/react; the root form is pnpm www dev | not measured |  |  | `[{"root": "apps/www", "argv": ["pnpm", "build:react"], "declared_in": "apps/www/package.json:7"}]` |  |  |  | 3000 | apps/www/lib/constants.ts:9 | web |  |
| starts | @chakra-ui/www | Documentation site |  | apps/www | next, start | project | dichiarato | apps/www/package.json:9 | "start": "next start" | Serves the built docs site. | `{"commands": [{"name": "pnpm build in apps/www", "at": "apps/www/package.json:8"}]}` |  | not measured |  |  |  |  |  |  | 3000 | apps/www/lib/constants.ts:9 | web |  |
| starts | @chakra-ui/react-mcp | MCP HTTP endpoints |  | apps/mcp | tsx, --watch, src/http.ts | project | dichiarato | apps/mcp/package.json:23 | "serve": "tsx --watch src/http.ts" | Starts the Express MCP server with Streamable HTTP and SSE endpoints; it listens only when NODE_ENV is not production. | `{"env": [{"name": "PORT", "at": "apps/mcp/src/http.ts:145"}, {"name": "NODE_ENV", "at": "apps/mcp/src/http.ts:148"}]}` |  | not measured |  |  |  |  |  |  | 3000 | apps/mcp/src/http.ts:145 |  |  |
| starts | sandbox-iframe | Iframe sandbox |  | sandbox/iframe | vite | project | dichiarato | sandbox/iframe/package.json:7 | "dev": "vite" | Starts the Vite dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | sandbox-iframe | Iframe sandbox |  | sandbox/iframe | vite, preview | project | dichiarato | sandbox/iframe/package.json:10 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | next-app-streaming | Next.js streaming sandbox |  | sandbox/next-app-streaming | next, dev, --webpack, --port, 3010 | project | dichiarato | sandbox/next-app-streaming/package.json:6 | "dev": "next dev --webpack --port 3010" | Starts the streaming sandbox. |  |  | not measured |  |  |  |  |  |  | 3010 | sandbox/next-app-streaming/package.json:6 | web |  |
| starts | next-app-streaming | Next.js streaming sandbox |  | sandbox/next-app-streaming | next, dev, --webpack, --port, 3010 | project | dichiarato | sandbox/next-app-streaming/package.json:7 | "dev:registry": "USE_EMOTION_REGISTRY=1 next dev | Starts the streaming sandbox with the Emotion registry. | `{"env": [{"name": "USE_EMOTION_REGISTRY", "at": "sandbox/next-app-streaming/app/layout.tsx:7"}]}` |  | not measured |  |  |  |  |  |  | 3010 | sandbox/next-app-streaming/package.json:7 | web | `{"USE_EMOTION_REGISTRY": "1"}` |
| starts | next-app-streaming | Next.js streaming sandbox |  | sandbox/next-app-streaming | next, start, --port, 3010 | project | dichiarato | sandbox/next-app-streaming/package.json:9 | "start": "next start --port 3010" | Serves the built streaming sandbox. |  |  | not measured |  |  |  |  |  |  | 3010 | sandbox/next-app-streaming/package.json:9 | web |  |
| starts | next-app | Next.js App Router sandbox |  | sandbox/next-app | next | project | dichiarato | sandbox/next-app/package.json:6 | "dev": "next" | Starts the Next.js dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | next-app | Next.js App Router sandbox |  | sandbox/next-app | next, start | project | dichiarato | sandbox/next-app/package.json:8 | "start": "next start" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | next-pages | Next.js Pages Router sandbox |  | sandbox/next-pages | next | project | dichiarato | sandbox/next-pages/package.json:6 | "dev": "next" | Starts the Next.js dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | next-pages | Next.js Pages Router sandbox |  | sandbox/next-pages | next, start | project | dichiarato | sandbox/next-pages/package.json:8 | "start": "next start" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | panda-preset | Panda preset sandbox |  | sandbox/panda-preset | vite | project | dichiarato | sandbox/panda-preset/package.json:7 | "dev": "vite" | Starts the Vite dev server with Panda through PostCSS. | `{"commands": [{"name": "pnpm build of @chakra-ui/panda-preset (Panda loads the preset package)", "at": "sandbox/panda-preset/panda.config.ts:4"}]}` |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | panda-preset | Panda preset sandbox |  | sandbox/panda-preset | vite, preview | project | dichiarato | sandbox/panda-preset/package.json:10 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | react-router-ts | React Router sandbox |  | sandbox/react-router | react-router, dev | project | dichiarato | sandbox/react-router/package.json:8 | "dev": "react-router dev" | Starts the React Router dev server. |  |  | not measured |  |  |  |  |  |  | 5173 | sandbox/react-router/README.md:100 | web |  |
| starts | react-router-ts | React Router sandbox |  | sandbox/react-router | react-router-serve, ./build/server/index.js | project | dichiarato | sandbox/react-router/package.json:9 | "start": "react-router-serve ./build/server/index.js" | Serves the built app. | `{"commands": [{"name": "react-router build", "at": "sandbox/react-router/package.json:7"}]}` | the Dockerfile CMD npm run start at sandbox/react-router/Dockerfile:22 would run this, but the image cannot be built at this commit (gaps) | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | remix-ts | Remix sandbox |  | sandbox/remix-ts | remix, vite:dev | project | dichiarato | sandbox/remix-ts/package.json:9 | "dev": "remix vite:dev" | Starts the Remix dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | remix-ts | Remix sandbox |  | sandbox/remix-ts | remix-serve, ./build/server/index.js | project | dichiarato | sandbox/remix-ts/package.json:11 | "start": "remix-serve ./build/server/index.js" | Serves the built app. | `{"commands": [{"name": "remix vite:build", "at": "sandbox/remix-ts/package.json:8"}]}` |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | shadow-dom | Shadow DOM sandbox |  | sandbox/shadow-dom | vite | project | dichiarato | sandbox/shadow-dom/package.json:7 | "dev": "vite" | Starts the Vite dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | shadow-dom | Shadow DOM sandbox |  | sandbox/shadow-dom | vite, preview | project | dichiarato | sandbox/shadow-dom/package.json:10 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | storybook-ts | Storybook sandbox |  | sandbox/storybook-ts | storybook, dev, -p, 6008 | project | dichiarato | sandbox/storybook-ts/package.json:8 | "dev": "storybook dev -p 6008" | Starts the sandbox Storybook. |  |  | not measured |  |  |  |  |  |  | 6008 | sandbox/storybook-ts/package.json:8 | web |  |
| starts | tanstack-router-ts | TanStack Router sandbox |  | sandbox/tanstack-router | vite | project | dichiarato | sandbox/tanstack-router/package.json:7 | "dev": "vite" | Starts the Vite dev server; the router plugin regenerates routeTree.gen.ts. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | tanstack-router-ts | TanStack Router sandbox |  | sandbox/tanstack-router | vite, preview | project | dichiarato | sandbox/tanstack-router/package.json:9 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | vite-jsx | Vite JSX sandbox |  | sandbox/vite-jsx | vite | project | dichiarato | sandbox/vite-jsx/package.json:7 | "dev": "vite" | Starts the Vite dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | vite-jsx | Vite JSX sandbox |  | sandbox/vite-jsx | vite, preview | project | dichiarato | sandbox/vite-jsx/package.json:10 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | vite-ts | Vite TypeScript sandbox |  | sandbox/vite-ts | vite | project | dichiarato | sandbox/vite-ts/package.json:6 | "dev": "vite" | Starts the Vite dev server. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |
| starts | vite-ts | Vite TypeScript sandbox |  | sandbox/vite-ts | vite, preview | project | dichiarato | sandbox/vite-ts/package.json:8 | "preview": "vite preview" | Serves the built sandbox. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | before | needs | in_daodan | whole_system | note | env | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | @chakra-ui/react-mcp | MCP stdio transport | apps/mcp | node, dist/stdio.js | proposal | proposto | Starts the MCP server on stdio, as the README's npx -y @chakra-ui/react-mcp does with the published package. | the bin chakra-ui-mcp is dist/stdio.js, built by the build script; an MCP client starts it and talks over standard input and output | apps/mcp/package.json:5, apps/mcp/package.json:27, apps/mcp/package.json:21, apps/mcp/src/stdio.ts:11 | `[{"root": "apps/mcp", "argv": ["pnpm", "build"], "declared_in": "apps/mcp/package.json:21"}]` | `{"env": [{"name": "CHAKRA_PRO_API_KEY", "at": "apps/mcp/src/stdio.ts:8"}]}` | not measured |  |  |  |  |
| starts | @chakra-ui/cli |  | packages/cli | node, bin/index.js, --help | proposal | proposto | Runs the local CLI. | the bin chakra is bin/index.js, which imports dist/esm/index.js built by build:fast; commander prints the commands | packages/cli/package.json:37, packages/cli/bin/index.js:2, packages/cli/package.json:43 | `[{"root": "packages/cli", "argv": ["pnpm", "build:fast"], "declared_in": "packages/cli/package.json:43"}]` |  | not measured |  |  |  |  |
| starts | @chakra-ui/codemod |  | packages/codemod | node, bin/index.js, --help | proposal | proposto | Runs the local codemod. | the bin chakra-codemod is bin/index.js, which imports dist/esm/index.js built by build:fast | packages/codemod/package.json:37, packages/codemod/bin/index.js:2, packages/codemod/package.json:43 | `[{"root": "packages/codemod", "argv": ["pnpm", "build:fast"], "declared_in": "packages/codemod/package.json:43"}]` |  | not measured |  |  |  |  |
| starts |  |  | . | pnpm, www, dev | proposal | proposto | Builds the packages and starts the docs site; the CLI reaches it only with CHAKRA_DOCS_URL and REGISTRY_URL set to it. | no file starts the parts together; the docs site is the one long-running part that the others (CLI, MCP) call, and it builds @chakra-ui/react itself before starting | package.json:26, apps/www/package.json:6, apps/www/package.json:7, package.json:18 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/composite-actions/install/action.yml:25"}, {"root": ".", "argv": ["pnpm", "build:fast"], "declared_in": "package.json:18"}]` |  | not measured | yes | the MCP server is started apart (pnpm mcp serve) and is not needed by the site; it calls the hard-coded https://chakra-ui.com (apps/mcp/src/lib/fetch.ts:29), not the local site |  |  |
| debug | @chakra-ui/www | Documentation site | apps/www | next, dev | proposal | proposto | Starts the docs site with the Node inspector open. | Next.js documents server-side debugging by starting next dev with NODE_OPTIONS=--inspect; the start entry is next dev | apps/www/package.json:6 |  |  | not measured |  |  | `{"NODE_OPTIONS": "--inspect"}` | web |
| debug | @chakra-ui/react-mcp | MCP HTTP endpoints | apps/mcp | tsx, --inspect, src/http.ts | proposal | proposto | Starts the MCP HTTP server with the Node inspector open. | tsx passes node's --inspect flag through; the serve script starts src/http.ts with tsx | apps/mcp/package.json:23 |  |  | not measured |  |  |  |  |
| debug | @chakra-ui/cli |  | packages/cli | node, --inspect-brk, bin/index.js | proposal | proposto | Runs the local CLI under the Node inspector. | the CLI is a Node program started from bin/index.js; --inspect-brk is Node's documented way to attach a debugger before the first line | packages/cli/package.json:37, packages/cli/bin/index.js:2 | `[{"root": "packages/cli", "argv": ["pnpm", "build:fast"], "declared_in": "packages/cli/package.json:43"}]` |  | not measured |  |  |  |  |
| debug | @chakra-ui/codemod |  | packages/codemod | node, --inspect-brk, bin/index.js | proposal | proposto | Runs the local codemod under the Node inspector. | the codemod is a Node program started from bin/index.js; --inspect-brk is Node's documented way to attach a debugger | packages/codemod/package.json:37, packages/codemod/bin/index.js:2 | `[{"root": "packages/codemod", "argv": ["pnpm", "build:fast"], "declared_in": "packages/codemod/package.json:43"}]` |  | not measured |  |  |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REGISTRY_URL | Base URL of the composition registry that snippet reads. | no | @chakra-ui/cli | starts | packages/cli/src/utils/fetch.ts:72 | no | packages/cli/src/utils/schema.ts:34 |  |  |
| CHAKRA_DOCS_URL | Base URL of the docs site API for component, docs and theme commands. | no | @chakra-ui/cli | starts | packages/cli/src/utils/fetch.ts:48 | no | packages/cli/src/utils/schema.ts:36 |  |  |
| HTTPS_PROXY | Optional proxy for the CLI's HTTP requests. | no | @chakra-ui/cli | starts | packages/cli/src/utils/fetch.ts:36 | no |  |  |  |
| CHAKRA_UI_PRO_API_KEY | Pro API key sent as x-api-key by blocks add; the CLI also loads it from a .env through dotenv. | yes | @chakra-ui/cli | starts | packages/cli/src/commands/blocks.ts:43 | no |  |  | adding Chakra UI Pro blocks |
| LOCAL | Makes typegen write into packages/react/src/styled-system/generated of the repository. | no | @chakra-ui/cli, chakra-ui | prepares | packages/cli/src/commands/typegen.ts:23, packages/cli/src/utils/io.ts:162 | no |  | `[{"where": "script", "at": "package.json:16", "how": "literal"}]` |  |
| DEBUG | Turns on debug logging and makes typegen dump chakra-config.json. | no | @chakra-ui/cli | starts, prepares | packages/cli/src/commands/typegen.ts:67 | no |  |  |  |
| CHAKRA_PRO_API_KEY | Pro API key of the stdio server; without it the two template tools are off. | yes | @chakra-ui/react-mcp | starts | apps/mcp/src/stdio.ts:8 | no |  | `[{"where": "docs", "at": "apps/mcp/README.md:39", "how": "empty"}]` | Pro template tools of the MCP server |
| PORT | Port of the MCP HTTP server, 3000 by default. | no | @chakra-ui/react-mcp | starts | apps/mcp/src/http.ts:145 | no | apps/mcp/src/http.ts:145 |  |  |
| NODE_ENV | production stops the MCP server from listening (Vercel), turns on Plausible in the site and drops development warnings of the library. | no | @chakra-ui/react-mcp, @chakra-ui/www, @chakra-ui/react | starts, builds | apps/mcp/src/http.ts:148, apps/www/app/layout.tsx:86, packages/react/src/styled-system/factory.tsx:95 | no |  |  |  |
| GITHUB_TOKEN | Octokit token of the site; in CI the changesets action uses it to open the release pull request. | yes | @chakra-ui/www, chakra-ui | starts, builds, release | apps/www/lib/get-github-stars.ts:4, .github/workflows/release.yml:54 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:54", "how": "secret"}]` | live GitHub star count on the home page |
| SLACK_ENTERPRISE_WEBHOOK_URL | Slack webhook the enterprise form would post to. | yes | @chakra-ui/www | starts | apps/www/app/actions.ts:4 | no |  |  | enterprise contact form (unused server action) |
| NEXT_PUBLIC_URL | Base URL of the site for llms links and the StackBlitz example fetch; http://localhost:3000 by default. | no | @chakra-ui/www | starts, builds | apps/www/lib/constants.ts:9 | no | apps/www/lib/constants.ts:9 |  |  |
| NEXT_PUBLIC_VERCEL_ENV | Vercel environment name, chooses the production or preview host. | no | @chakra-ui/www | builds, starts | apps/www/lib/constants.ts:2 | no |  |  |  |
| NEXT_PUBLIC_VERCEL_PROJECT_PRODUCTION_URL | Production host given by Vercel. | no | @chakra-ui/www | builds, starts | apps/www/lib/constants.ts:3 | no |  |  |  |
| NEXT_PUBLIC_VERCEL_URL | Deployment host given by Vercel. | no | @chakra-ui/www | builds, starts | apps/www/lib/constants.ts:4 | no |  |  |  |
| VELITE_STARTED | Guard set by next.config.mjs so that the Velite build runs once per process. | no | @chakra-ui/www | starts, builds | apps/www/next.config.mjs:46 | no |  | `[{"where": "script", "at": "apps/www/next.config.mjs:47", "how": "literal"}]` |  |
| SLACK_WEBHOOK_URL | Slack incoming webhook of the release announcement. | yes | chakra-ui | release | scripts/slack.ts:13 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:60", "how": "secret"}]` |  |
| NPM_TOKEN | npm token for changesets publish and for the MCP release script, which reads it from apps/mcp/.env. | yes | chakra-ui, @chakra-ui/react-mcp | release | apps/mcp/scripts/release.sh:13, .github/workflows/release.yml:53 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:53", "how": "secret"}]` |  |
| NODE_AUTH_TOKEN | npm token read through the .npmrc that setup-node writes for registry.npmjs.org. | yes | chakra-ui | release | .github/workflows/release.yml:52 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:52", "how": "secret"}]` |  |
| USE_EMOTION_REGISTRY | Wraps the streaming sandbox in an Emotion registry. | no | next-app-streaming | starts | sandbox/next-app-streaming/app/layout.tsx:7 | no |  | `[{"where": "script", "at": "sandbox/next-app-streaming/package.json:7", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  | api key | CHAKRA_UI_PRO_API_KEY | The CLI sends the Pro key as x-api-key to pro.chakra-ui.com to fetch a block. | Chakra UI Pro API | packages/cli/src/commands/blocks.ts:43 | packages/cli/src/utils/fetch.ts:165 | `{"from": "external", "env": ["CHAKRA_UI_PRO_API_KEY"], "at": "packages/cli/src/commands/blocks.ts:43"}` | Pro block installation |
|  | MCP stdio transport | api key | CHAKRA_PRO_API_KEY | The stdio MCP server forwards its Pro key to the Pro API for the template tools. | Chakra UI Pro API | apps/mcp/src/stdio.ts:8 | apps/mcp/src/lib/fetch.ts:134 | `{"from": "external", "env": ["CHAKRA_PRO_API_KEY"], "at": "apps/mcp/src/stdio.ts:8", "documented_in": "apps/mcp/README.md:39"}` | Premium template retrieval |
|  | MCP HTTP endpoints | api key | x-api-key | An MCP client sends its Pro key in the x-api-key header; the server forwards it to the Pro API. | Chakra UI Pro API | apps/mcp/src/http.ts:21 | apps/mcp/src/lib/fetch.ts:134 | `{"from": "external", "env": [], "at": "apps/mcp/src/http.ts:21"}` | Premium template retrieval |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| skills/, .claude/, .changelog/, packages/codemod/docs/ and the README, CHANGELOG, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY and CLAUDE files | documentation and agent instructions, owned only by the root node |
| media/, .vscode/, .github/ISSUE_TEMPLATE, .github/DISCUSSION_TEMPLATE, .github/FUNDING.yml, .github/stale.yml, .all-contributorsrc, .prettierrc, .prettierignore, .npmrc, .nvmrc | images, editor settings and repository metadata with no runtime role |
| apps/www/app/actions.ts submitEnterpriseForm, a server action that posts an enterprise contact form to SLACK_ENTERPRISE_WEBHOOK_URL | no file of the repository imports it at this commit, so no flow reaches it |
| the deployments of chakra-ui.com, chakra-v3-docs.vercel.app (default REGISTRY_URL of the CLI) and storybook.chakra-ui.com | the Vercel project settings and the Storybook hosting are outside the repository; the CLI and MCP arrows go to the Docs data API code that those deployments serve |
| the arrows CLI -> Docs data API and MCP tools -> Docs data API | they hold when CHAKRA_DOCS_URL (CLI) and the hard-coded https://chakra-ui.com (MCP) point at a deployment of apps/www; nothing in the repository proves which commit is deployed |
| scripts/symlink.ts (local:sync, local:revert) links the packages to a local zag checkout; scripts/play.ts writes an exports map | the zag repository is outside the checkout and play.ts is a one-off helper that no script names |
| the Open Graph image route GET /og | no code calls it: only the openGraph metadata of the pages points at it (apps/www/app/docs/[...slug]/page.tsx:85), and social networks fetch it from there |
| sandbox/react-router/Dockerfile | copies package-lock.json, which the sandbox does not have, and npm ci cannot resolve its workspace:* dependencies |
| the MCP server release flow at this commit | apps/mcp/scripts/release.sh:32 runs pnpm release-it --config ../release-it.json from apps/mcp, and apps/release-it.json does not exist (the configuration is apps/mcp/release-it.json): the flow is drawn as the script means it, but it fails as written |

### Of the graph

| what | class |
| --- | --- |
| the routes of apps/www are files: no line writes the path of a page or route handler, it comes from the place of the file under app/; each route's at is its default export or GET with a literal | file_based_routing |
| the CLI and the MCP server call a deployed docs site (CHAKRA_DOCS_URL, REGISTRY_URL, hard-coded https://chakra-ui.com): the routes are joined to the apps/www code by path; which commit is deployed is not in the repository | deployed_counterpart |
| /r/examples/*.json and /compositions/*.json are static files of apps/www/public, not route handlers; their handler is the folder | static_file_route |
| apps/www/app/actions.ts::submitEnterpriseForm is a server action that no file imports at this commit | dead_code |
| the about 1,400 example components of apps/compositions/src/examples and the 120 component folders of packages/react/src/components are not enumerated as entry points: they are imported by the docs pages, Storybook and the registry scripts, not started | not_enumerated |
| the .velite module that the docs pages and llms routes import is generated at next dev or next build by velite.config.ts and is git-ignored | generated_not_in_checkout |
| sandbox/react-router/Dockerfile copies package-lock.json, which is not in the sandbox, and runs npm ci on a package with workspace:* dependencies | broken_at_commit |
| apps/mcp/scripts/release.sh runs pnpm release-it --config ../release-it.json from apps/mcp, where apps/release-it.json does not exist; the configuration is apps/mcp/release-it.json | broken_at_commit |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @chakra-ui/cli | blocks add and the MCP template tools | they need a Chakra UI Pro API key, an account of a third party; the site, the docs API and the other commands need no login | external_account_required |
| @chakra-ui/react | the component library | a library imported by apps; Storybook, the docs site and the sandboxes render it | not_started |
| @chakra-ui/charts | the charts library | a library imported by the compositions and the docs site | not_started |
| @chakra-ui/panda-preset | the Panda preset | a preset loaded by Panda CSS in a consumer (sandbox/panda-preset) | not_started |
| @chakra-ui/compositions | the example and snippet registry | source files imported by the docs site, Storybook and the registry scripts; it has no start script | not_started |
| @chakra-ui/charts | no test file | no *test.ts(x) under packages/charts | no_tests |
| @chakra-ui/panda-preset | no test file | no *test.ts(x) under packages/panda-preset | no_tests |
| @chakra-ui/www | no test file | the docs site has no tests; check:illustrations is a script check, not a test runner | no_tests |
| @chakra-ui/compositions | no test file | no *test.ts(x) under apps/compositions | no_tests |
| @chakra-ui/react-mcp | no test file | no *test.ts(x) under apps/mcp | no_tests |
| storybook-ts | test script is a placeholder | sandbox/storybook-ts/package.json:7 echoes an error and exits 1 | no_tests |
| sandbox-iframe | no test file | a demo app | no_tests |
| next-app-streaming | no test file | a demo app | no_tests |
| next-app | no test file | a demo app | no_tests |
| next-pages | no test file | a demo app | no_tests |
| panda-preset | no test file | a demo app | no_tests |
| react-router-ts | no test file | a demo app | no_tests |
| remix-ts | no test file | a demo app | no_tests |
| shadow-dom | no test file | a demo app | no_tests |
| tanstack-router-ts | no test file | a demo app | no_tests |
| vite-jsx | no test file | a demo app | no_tests |
| vite-ts | no test file | a demo app | no_tests |
| chakra-ui | Storybook, Documentation site and the twelve sandbox interfaces | no browser test runner (Playwright, Cypress, Storybook test runner) is configured; the root tests render components in jsdom only | no_ui_tests |
| chakra-ui | Storybook | no debug configuration (.vscode has no launch.json); the stories run in the browser | no_debug |
| sandbox-iframe | no debug configuration | browser demo; no launch configuration | no_debug |
| next-app-streaming | no debug configuration | demo app; no launch configuration | no_debug |
| next-app | no debug configuration | demo app; no launch configuration | no_debug |
| next-pages | no debug configuration | demo app; no launch configuration | no_debug |
| panda-preset | no debug configuration | browser demo; no launch configuration | no_debug |
| react-router-ts | no debug configuration | demo app; no launch configuration | no_debug |
| remix-ts | no debug configuration | demo app; no launch configuration | no_debug |
| shadow-dom | no debug configuration | browser demo; no launch configuration | no_debug |
| storybook-ts | no debug configuration | browser demo; no launch configuration | no_debug |
| tanstack-router-ts | no debug configuration | browser demo; no launch configuration | no_debug |
| vite-jsx | no debug configuration | browser demo; no launch configuration | no_debug |
| vite-ts | no debug configuration | browser demo; no launch configuration | no_debug |
| chakra-ui | serve:storybook | pnpx serve uses its own default port; no file names it | port_not_declared |
| sandbox-iframe | vite and vite preview | the Vite defaults; vite.config.ts sets no server port | port_not_declared |
| next-app | next and next start | the Next.js default; no file names it | port_not_declared |
| next-pages | next and next start | the Next.js default; no file names it | port_not_declared |
| panda-preset | vite and vite preview | the Vite defaults; vite.config.ts sets no server port | port_not_declared |
| react-router-ts | react-router-serve | the tool's default; no file names it (the README names 5173 only for the dev server, and 3000 only for docker run) | port_not_declared |
| remix-ts | remix vite:dev and remix-serve | the tools' defaults; no file names them | port_not_declared |
| shadow-dom | vite and vite preview | the Vite defaults; vite.config.ts sets no server port | port_not_declared |
| tanstack-router-ts | vite and vite preview | the Vite defaults; vite.config.ts sets no server port | port_not_declared |
| vite-jsx | vite and vite preview | the Vite defaults; vite.config.js sets no server port | port_not_declared |
| vite-ts | vite and vite preview | the Vite defaults; vite.config.ts sets no server port | port_not_declared |
| chakra-ui | lint (package.json:29, CI quality.yml:49), format:check (:30, CI quality.yml:75), format:write (:31), typecheck (:22, CI quality.yml:62), bench (:24), clean, clean:modules, clean:storybook, slack (:38), next:enter, next:exit, version (:41), release (:42, CI release.yml:48), version:dev, release:dev, and the forwarding scripts react, www, mcp, panda | lint, format, type check, benchmark, cleanup, release and forwarding commands are none of the five kinds | other_kind |
| @chakra-ui/react | typecheck, clean, prepack and postpack (scripts/conditions.ts) | type check, cleanup and release packaging | other_kind |
| @chakra-ui/charts | typecheck, clean, prepack, postpack | type check, cleanup and release packaging | other_kind |
| @chakra-ui/cli | typecheck, clean, prepack, postpack | type check, cleanup and release packaging | other_kind |
| @chakra-ui/codemod | typecheck, clean, prepack, postpack | type check, cleanup and release packaging | other_kind |
| @chakra-ui/panda-preset | typecheck, clean (tsx scripts/clean.ts), prepack, postpack | type check, cleanup and release packaging | other_kind |
| @chakra-ui/www | lint (next lint), check:illustrations | lint and a content check | other_kind |
| @chakra-ui/compositions | typecheck, lint | type check and lint | other_kind |
| @chakra-ui/react-mcp | release (scripts/release.sh, release-it) | release; note that the script passes --config ../release-it.json from apps/mcp, while the file is apps/mcp/release-it.json | other_kind |
| sandbox-iframe | lint | lint | other_kind |
| next-app-streaming | type-check | type check | other_kind |
| next-app | type-check | type check | other_kind |
| next-pages | type-check | type check | other_kind |
| panda-preset | lint | lint | other_kind |
| react-router-ts | typecheck (react-router typegen && tsc) | type check | other_kind |
| remix-ts | lint, typecheck | lint and type check | other_kind |
| shadow-dom | lint | lint | other_kind |
| vite-jsx | lint | lint | other_kind |
| chakra-ui | local:sync and local:revert (tsx scripts/symlink.ts) | they link the packages to a zag checkout found next to the repository, outside the checkout | outside_repository |
| react-router-ts | the Dockerfile build and its CMD npm run start | sandbox/react-router/Dockerfile:7 copies package-lock.json, which the sandbox does not have, and npm ci cannot resolve its workspace:* dependencies: the image cannot be built at this commit | not_established |
| @chakra-ui/react-mcp | the deployment of the HTTP server on Vercel | vercel.json only rewrites to /api; the build of api/index.js by tsup and the Vercel project settings that serve it are not fully in the repository | not_established |
