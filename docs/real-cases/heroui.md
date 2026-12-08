# HeroUI (`heroui`)

Written by `python tests/references/case_pages.py` from the references in `examples/heroui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/heroui-inc/heroui |
| commit | 9adb9c89305ed814ff160a7368b7e8575a50f790 |
| licence | Apache-2.0 |
| why | HeroUI v3 is a React component library built on React Aria Components with a Tailwind CSS v4 style package, released from a pnpm and Turborepo monorepo that also holds its Next.js documentation site (with a public agent API, LLM text routes and newsletter forms), a Storybook and a shared test harness; the case proves a library workspace whose published packages export their source, beside a docs app wired to several hosted services. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 71 |
| flows | 25 |
| flow steps | 99 |
| modules | 7 |
| entry points | 88 |
| routes joined to callers | 17 |
| external calls | 36 |
| stores | 17 |
| declared commands | 49 |
| proposed commands | 2 |
| environment variables | 27 |
| of which secret | 5 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HeroUI | altro |  |  |  | The HeroUI v3 monorepo: the React component library on React Aria Components, its Tailwind CSS v4 style package and default theme, the documentation site with its agent API, a Storybook, a shared test harness, shared code standards, agent skills and the build and release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"heroui\""}, {"at": "pnpm-workspace.yaml:2", "has": "\"apps/*\""}]` |  |  |  |  |  |  |  |
| Component library | altro |  | HeroUI |  | The published @heroui/react package: accessible React components built on React Aria Components and styled by @heroui/styles. | packages/react | `[{"at": "packages/react/package.json:2", "has": "\"name\": \"@heroui/react\""}, {"at": "packages/react/package.json:4", "has": "Beautiful and modern React UI library"}]` |  |  |  |  |  |  |  |
| Components | funzionalità |  | Component library |  | About 85 component folders (button, select, calendar, table, toast, ...), each a component on a React Aria primitive, its index and its stories; the package entry re-exports them. | packages/react/src/components, packages/react/src/index.ts, packages/react/src/styles.css, packages/react/src/version.ts | `[{"at": "packages/react/src/index.ts:4", "has": "export * from \"./components\""}, {"at": "packages/react/src/components/button/button.tsx:8", "has": "react-aria-components/Button"}]` |  |  |  |  |  |  |  |
| Hooks and utilities | funzionalità |  | Component library |  | Shared hooks (media query, overlay state, theme, measured height) and helpers (composition, collection prop injection, variants) the components use and the package exports. | packages/react/src/hooks, packages/react/src/utils | `[{"at": "packages/react/src/hooks/index.ts:1", "has": "use-css-variable"}, {"at": "packages/react/src/utils/index.ts:3", "has": "export * from \"./compose\""}]` |  |  |  |  |  |  |  |
| Library tests | altro |  | Component library |  | Vitest suites of the components in two projects: jsdom and server-rendering tests, and Playwright Chromium browser tests. | packages/react/tests, packages/react/vitest.config.ts | `[{"at": "packages/react/vitest.config.ts:58", "has": "name: \"react-jsdom\""}, {"at": "packages/react/vitest.config.ts:77", "has": "name: \"react-browser\""}]` |  |  |  |  |  |  |  |
| Library build scripts | altro |  | Component library |  | The Rollup build with directives, declarations and bundle sizes, the component scaffolder, and the prepack steps that write the agent docs folder and rewrite the exports. | packages/react/scripts, packages/react/rollup.config.mjs, packages/react/clean-package.config.json | `[{"at": "packages/react/scripts/build.mjs:22", "has": "rollup -c rollup.config.mjs"}, {"at": "packages/react/package.json:61", "has": "\"prepack\""}]` |  |  |  |  |  |  |  |
| Styles package | altro |  | HeroUI |  | The published @heroui/styles package: the layered CSS of every component, the default theme and the tailwind-variants recipes. | packages/styles | `[{"at": "packages/styles/package.json:2", "has": "\"name\": \"@heroui/styles\""}, {"at": "packages/styles/package.json:4", "has": "HeroUI core styles and Tailwind plugin"}]` |  |  |  |  |  |  |  |
| Component style variants | funzionalità |  | Styles package |  | One tailwind-variants recipe per component that maps variant props (size, variant, state) to the CSS class names. | packages/styles/src | `[{"at": "packages/styles/src/components/button/button.styles.ts:5", "has": "export const buttonVariants = tv({"}]` |  |  |  |  |  |  |  |
| Component CSS | funzionalità |  | Styles package |  | The Tailwind CSS v4 entry stylesheet and the class rules of each component, base, utilities and variants, in cascade layers. | packages/styles/components, packages/styles/base, packages/styles/utilities, packages/styles/variants, packages/styles/index.css | `[{"at": "packages/styles/index.css:6", "has": "@import \"tailwindcss\";"}, {"at": "packages/styles/components/button.css:4", "has": ".button {"}]` |  |  |  |  |  |  |  |
| Default theme | funzionalità |  | Styles package |  | The CSS variables of the default light and dark theme and the theme's component customisations. | packages/styles/themes | `[{"at": "packages/styles/themes/default/index.css:5", "has": "@import \"./variables.css\" layer(theme);"}]` |  |  |  |  |  |  |  |
| Styles build scripts | altro |  | Styles package |  | The Rollup build of the recipes, the declarations, the copy of the CSS folders into dist and the minified heroui.min.css. | packages/styles/scripts, packages/styles/rollup.config.mjs, packages/styles/clean-package.config.json | `[{"at": "packages/styles/scripts/build.mjs:36", "has": "npx @tailwindcss/cli -i ./dist/index.css -o dist/heroui.min.css --minify"}]` |  |  |  |  |  |  |  |
| Documentation site | applicazione |  | HeroUI | Browser, Vercel | The Next.js and Fumadocs site of HeroUI React and HeroUI Native in English and Chinese: home, documentation, theme builder, docs agent, search, and machine-readable routes for coding agents. | apps/docs | `[{"at": "apps/docs/package.json:2", "has": "\"name\": \"@heroui/docs\""}, {"at": "apps/docs/next.config.ts:39", "has": "const ASSET_PREFIX = \"/docs-static\";"}]` |  |  |  |  |  |  |  |
| Request proxy | gateway |  | Documentation site |  | The Next.js proxy that answers gone paths, rewrites requests that accept Markdown to the agent markdown route and redirects unprefixed paths to the default locale; plus the configured redirects. | apps/docs/src/proxy.ts, apps/docs/next-redirects.ts | `[{"at": "apps/docs/src/proxy.ts:93", "has": "export function proxy(request: NextRequest)"}]` |  |  |  |  |  |  |  |
| Home page | schermata |  | Documentation site | Browser | The landing page of the site with the component showcase, theme switch and the HeroUI Pro banner. | apps/docs/src/app/[lang]/(home)/page.tsx, apps/docs/src/app/[lang]/(home)/layout.tsx, apps/docs/src/app/[lang]/(home)/components, apps/docs/src/app/[lang]/(home)/home-layout-links.tsx | `[{"at": "apps/docs/src/app/[lang]/(home)/page.tsx:11", "has": "export default async function HomePage"}]` |  |  |  |  |  |  |  |
| About, contact and privacy pages | schermata |  | Documentation site | Browser | The pages titled About HeroUI, Contact HeroUI and HeroUI Privacy. | apps/docs/src/app/[lang]/(home)/about/page.tsx, apps/docs/src/app/[lang]/(home)/contact/page.tsx, apps/docs/src/app/[lang]/(home)/privacy/page.tsx | `[{"at": "apps/docs/src/app/[lang]/(home)/about/page.tsx:9", "has": "About HeroUI"}]` |  |  |  |  |  |  |  |
| Documentation pages | schermata |  | Documentation site | Browser | The /[lang]/docs pages of HeroUI React and HeroUI Native: MDX content with live component previews, code, prop tables, related components and page actions. | apps/docs/src/app/[lang]/docs, apps/docs/src/components, apps/docs/src/mdx-components.tsx, apps/docs/src/mdx-components, apps/docs/src/lib/source.ts | `[{"at": "apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx:63", "has": "source.getPage(params.slug, params.lang)"}]` |  |  |  |  |  |  |  |
| Search dialog | funzionalità |  | Documentation pages |  | The ⌘K dialog that queries the search route, filters Pro components and can hand a question to the docs agent. | apps/docs/src/components/search-dialog.tsx | `[{"at": "apps/docs/src/components/search-dialog.tsx:218", "has": "useDocsSearch({locale, tag: framework, type: \"fetch\"})"}]` |  |  |  |  |  |  |  |
| Docs agent | funzionalità |  | Documentation pages |  | The HeroUI Agent sidebar opened with ⌘I: it gets an anonymous token from the agent token route and answers with client tools that read the docs agent API and change the page's theme. | apps/docs/src/components/ai, apps/docs/src/lib/heroui-agent.ts | `[{"at": "apps/docs/src/components/ai/heroui-docs-agent.tsx:89", "has": "<HeroUIAgent"}]` |  |  |  |  |  |  |  |
| Newsletter form | funzionalità |  | Documentation pages |  | An e-mail form offered to MDX pages that posts to the newsletter route. | apps/docs/src/components/newsletter-form.tsx | `[{"at": "apps/docs/src/components/newsletter-form.tsx:58", "has": "fetch(\"/api/newsletter\""}]` |  |  |  |  |  |  |  |
| Theme builder | schermata |  | Documentation site | Browser | The /[lang]/themes page that edits colours, radius and fonts of a theme in the URL, previews HeroUI components with it and shows the CSS variables to copy. | apps/docs/src/app/[lang]/themes | `[{"at": "apps/docs/src/app/[lang]/themes/page.tsx:58", "has": "export default async function ThemeBuilderPage"}]` |  |  |  |  |  |  |  |
| Native showcase pages | schermata |  | Documentation site | Browser | Fallback pages for links to the HeroUI Native showcase app (open in the app, privacy policy) and the app-link association files. | apps/docs/src/app/docs/native-showcase, apps/docs/public/.well-known | `[{"at": "apps/docs/src/app/docs/native-showcase/components/[[...slug]]/page.tsx:36", "has": "Open in ${NATIVE_APP.NAME}"}]` |  |  |  |  |  |  |  |
| Documentation content | altro |  | Documentation site |  | The MDX pages and meta files of React and Native documentation in en and cn, compiled by fumadocs-mdx into the .source modules. | apps/docs/content, apps/docs/source.config.ts | `[{"at": "apps/docs/source.config.ts:7", "has": "dir: \"content/docs\""}]` |  |  |  |  |  |  |  |
| Component demos | altro |  | Documentation site |  | About 780 demo components per language that the previews render and the LLM text embeds as source. | apps/docs/src/demos, apps/docs/src/components-registry.ts | `[{"at": "apps/docs/src/demos/index.ts:4", "has": "import {demos as cnDemos} from \"./cn\";"}]` |  |  |  |  |  |  |  |
| Search route | servizio o API |  | Documentation site | Vercel | The Fumadocs advanced search index over every page in both languages, tagged web or native. | apps/docs/src/app/api/search | `[{"at": "apps/docs/src/app/api/search/route.ts:6", "has": "createI18nSearchAPI(\"advanced\""}]` | GET /api/search |  |  |  |  |  |  |
| Newsletter routes | servizio o API |  | Documentation site | Vercel | Route handlers that validate an e-mail and add it as a Loops contact or a Featurebase changelog subscriber. | apps/docs/src/app/api/newsletter, apps/docs/src/app/api/changelog | `[{"at": "apps/docs/src/app/api/newsletter/route.ts:5", "has": "export async function POST"}, {"at": "apps/docs/src/app/api/changelog/route.ts:5", "has": "export async function POST"}]` | POST /api/newsletter, POST /api/changelog |  |  |  |  |  |  |
| Agent token route | servizio o API |  | Documentation site | Vercel | Exchanges an anonymous visitor id for a HeroUI Agent token of the docs agent, with the server's agent API key. | apps/docs/src/app/api/heroui-agent | `[{"at": "apps/docs/src/app/api/heroui-agent/auth-token/route.ts:8", "has": "export async function POST(request: Request)"}]` | POST /api/heroui-agent/auth-token |  |  |  |  |  |  |
| Docs agent API | servizio o API |  | Documentation site | Vercel | The public read-only JSON API for coding agents: a description, health, search over the docs and one page as Markdown; any other path answers 404. | apps/docs/src/app/api/agent, apps/docs/src/lib/agent-api.ts | `[{"at": "apps/docs/src/app/api/agent/search/route.ts:60", "has": "searchAgentDocs(query, platform, limit, locale)"}]` | GET /api/agent, GET /api/agent/health, GET /api/agent/search, GET /api/agent/page, GET /api/agent/[...path] |  |  |  |  |  |  |
| LLM text routes | servizio o API |  | Documentation site | Vercel | Plain-text and Markdown renderings of the documentation for language models: indexes, full text per platform, one page as MDX, and any page as Markdown when the request accepts it. | apps/docs/src/app/llms.txt, apps/docs/src/app/llms-full.txt, apps/docs/src/app/llms-components.txt, apps/docs/src/app/llms-patterns.txt, apps/docs/src/app/llms.mdx, apps/docs/src/app/llms-raw.mdx, apps/docs/src/app/react, apps/docs/src/app/native, apps/docs/src/app/agent-markdown, apps/docs/src/lib/get-llm-text.ts, apps/docs/src/lib/llms-utils.ts, apps/docs/src/lib/llms-platform-handlers.ts, apps/docs/src/lib/agent-markdown.ts | `[{"at": "apps/docs/src/app/llms.txt/route.ts:20", "has": "export async function GET()"}, {"at": "apps/docs/src/lib/get-llm-text.ts:93", "has": "export async function getLLMText(page: Page)"}]` | GET /llms.txt, GET /llms-full.txt, GET /llms-components.txt, GET /llms-patterns.txt, GET /llms.mdx/[...slug], GET /llms-raw.mdx/[...slug], GET /react/llms.txt, GET /native/llms.txt, GET /agent-markdown |  |  |  |  |  |  |
| Agent discovery routes | servizio o API |  | Documentation site | Vercel | Well-known documents that describe the agent API, its OpenAPI document and the HeroUI MCP servers, and that state the public APIs need no authentication. | apps/docs/src/app/.well-known/api-catalog, apps/docs/src/app/.well-known/mcp, apps/docs/src/app/.well-known/openapi, apps/docs/src/app/.well-known/jwks.json, apps/docs/src/app/.well-known/oauth-authorization-server, apps/docs/src/app/.well-known/oauth-protected-resource, apps/docs/src/app/.well-known/openid-configuration, apps/docs/src/app/openapi.json, apps/docs/src/lib/agent-discovery.ts, apps/docs/src/lib/agent-openapi.ts, apps/docs/src/lib/agent-mcp.ts | `[{"at": "apps/docs/src/app/.well-known/oauth-authorization-server/route.ts:14", "has": "currently unauthenticated and read-only"}]` | GET /.well-known/api-catalog, GET /.well-known/mcp, GET /.well-known/mcp/server-card.json, GET /.well-known/openapi/[api], GET /.well-known/jwks.json, GET /.well-known/oauth-authorization-server, GET /.well-known/oauth-protected-resource, GET /.well-known/openid-configuration, GET /openapi.json |  |  |  |  |  |  |
| Skill distribution routes | servizio o API |  | Documentation site | Vercel | The install script for the HeroUI agent skills and the skill tarballs it downloads, plus their discovery index. | apps/docs/src/app/install, apps/docs/src/app/skills, apps/docs/src/app/.well-known/agent-skills, apps/docs/skills/install.sh, apps/docs/src/lib/skills-constants.mjs | `[{"at": "apps/docs/src/app/install/route.ts:31", "has": "path.join(process.cwd(), \"skills\", \"install.sh\")"}]` | GET /install, GET /skills/[skill], GET /.well-known/agent-skills/index.json |  |  |  |  |  |  |
| Site metadata routes | servizio o API |  | Documentation site | Vercel | Open Graph images of the pages, the RSS feed, robots rules, the sitemap and the web app manifest. | apps/docs/src/app/og, apps/docs/src/app/rss.xml, apps/docs/src/app/robots.txt, apps/docs/src/app/sitemap.ts, apps/docs/src/app/manifest.ts, apps/docs/src/lib/rss.ts | `[{"at": "apps/docs/src/app/og/[...slug]/route.tsx:8", "has": "import {ImageResponse} from \"next/og\";"}]` | GET /og/[...slug], GET /rss.xml, GET /robots.txt, GET /sitemap.xml, GET /manifest.webmanifest |  |  |  |  |  |  |
| Docs build scripts | altro |  | Documentation site |  | The predev and prebuild steps that pack each agent skill into a tarball and generate the theme preset CSS. | apps/docs/scripts | `[{"at": "apps/docs/package.json:9", "has": "node scripts/build-skills.mjs && node scripts/build-theme-presets.mjs"}]` |  |  |  |  |  |  |  |
| Docs tests | altro |  | Documentation site |  | Vitest suites of the site's libraries, links, redirects and translations, and a script that runs the skill scripts against an MCP API environment. | apps/docs/tests, apps/docs/vitest.config.ts, apps/docs/test_skills_scripts.mjs | `[{"at": "apps/docs/vitest.config.ts:36", "has": "include: [\"tests/**/*.test.{ts,tsx}\"]"}]` |  |  |  |  |  |  |  |
| Browser preferences | entità |  | Documentation site | Browser | What the site keeps in the visitor's local storage: the design theme, the vibrant palette, custom fonts of the theme builder and a cache of the GitHub star count. | apps/docs/src/utils/design-theme.ts, apps/docs/src/hooks/use-design-theme.ts, apps/docs/src/components/design-theme-script.tsx, apps/docs/src/app/[lang]/themes/hooks/use-custom-fonts.ts | `[{"at": "apps/docs/src/utils/design-theme.ts:35", "has": "window.localStorage.setItem(DESIGN_THEME_STORAGE_KEY, themeId)"}]` |  |  |  |  |  |  |  |
| Storybook | applicazione |  | HeroUI | Browser | The private Storybook of the component stories, with theme, locale, reduced motion, strict mode and react-scan toolbars. | packages/storybook | `[{"at": "packages/storybook/package.json:7", "has": "storybook dev --host 127.0.0.1 --port 6006 --no-open"}, {"at": "packages/storybook/.storybook/main.ts:19", "has": "../../react/src/**/*.stories.@(ts\|tsx)"}]` |  |  |  |  |  |  |  |
| Test harness | altro |  | HeroUI |  | The private @heroui/testing package: Vitest configurations for jsdom and Playwright Chromium, setup files and render, user and timer helpers. | packages/testing | `[{"at": "packages/testing/configs/browser.mjs:20", "has": "instances: [{browser: \"chromium\"}]"}, {"at": "packages/testing/helpers/index.ts:1", "has": "export {render"}]` |  |  |  |  |  |  |  |
| Code standards | altro |  | HeroUI |  | The private @heroui/standard package: shared ESLint, Prettier and tsconfig presets of every member. | packages/standard | `[{"at": "packages/standard/package.json:5", "has": "Standardized code style & lint rules for HeroUI."}]` |  |  |  |  |  |  |  |
| Agent skills | altro |  | HeroUI |  | Four agent skills (react, native, migration, theming) whose scripts fetch component docs, themes and migration guides for a coding agent. | skills | `[{"at": "skills/heroui-react/scripts/get_component_docs.mjs:20", "has": "https://mcp-api.heroui.com"}]` |  |  |  |  |  |  |  |
| Repository automation | altro |  | HeroUI |  | The workspace tasks, the Git hooks and the GitHub Actions workflows that check, build and release the packages. | .github, .husky, package.json, turbo.json, pnpm-workspace.yaml, lint-staged.config.mjs, commitlint.config.mjs, eslint.config.mjs, prettier.config.mjs | `[{"at": "turbo.json:23", "has": "\"build\": {"}]` |  |  |  |  |  |  |  |
| Workspace tasks | altro |  | Repository automation |  | The root pnpm scripts that run Turborepo tasks (dev, build, lint, typecheck, test) filtered to members. | package.json, turbo.json, pnpm-workspace.yaml | `[{"at": "package.json:18", "has": "turbo build --filter=@heroui/styles --filter=@heroui/react"}]` |  |  |  |  |  |  |  |
| Quality workflow | altro |  | Repository automation | Github Actions | The QA workflow of pull requests: build, lint and typecheck, browser and jsdom tests with coverage, and a preview release on pkg.pr.new. | .github/workflows/QA.yaml, .github/common-actions/install/action.yml | `[{"at": ".github/workflows/QA.yaml:1", "has": "name: QA"}]` |  |  |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | On a v* tag: lint, typecheck, test, build, a GitHub release with the changelog, and npm publish of @heroui/styles then @heroui/react. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:1", "has": "name: Release"}]` |  |  |  |  |  |  |  |
| MCP extraction trigger | altro |  | Repository automation | Github Actions | A workflow started by a Vercel deployment event that asks the heroui-mcp repository to extract the React and Native docs again. | .github/workflows/trigger-mcp-extraction.yml | `[{"at": ".github/workflows/trigger-mcp-extraction.yml:6", "has": "vercel.deployment.success"}]` |  |  |  |  |  |  |  |
| Git hooks | altro |  | Repository automation |  | Husky hooks: lint-staged with ESLint and Prettier before a commit, commitlint on the message, pnpm install after a merge or rebase that changed the lockfile. | .husky, lint-staged.config.mjs, commitlint.config.mjs | `[{"at": ".husky/pre-commit:1", "has": "pnpm lint-staged -c lint-staged.config.mjs"}]` |  |  |  |  |  |  |  |
| Developer | attore | external |  |  | A contributor who runs the workspace, or a developer who installs the packages and the skills in an app. |  | `[{"at": "package.json:16", "has": "\"dev\": \"dotenv -- turbo dev --filter=@heroui/storybook\""}]` |  | package.json:16 |  |  |  |  |  |
| Site visitor | attore | external |  |  | A person reading the documentation site. |  | `[{"at": "apps/docs/src/app/[lang]/(home)/page.tsx:11", "has": "HomePage"}]` |  | apps/docs/src/app/[lang]/(home)/page.tsx:11 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the site, Storybook and the pages of a caller application. |  | `[{"at": "apps/docs/src/app/[lang]/layout.tsx:48", "has": "<html"}]` |  | apps/docs/src/app/[lang]/layout.tsx:48 |  |  |  |  |  |
| Caller application | applicazione | external |  |  | A React 19 application with Tailwind CSS v4 that imports @heroui/react and the @heroui/styles stylesheet. |  | `[{"at": "packages/react/package.json:103", "has": "\"react\": \">=19.0.0\""}]` |  | packages/react/package.json:103, packages/styles/package.json:19 | piattaforma di integrazione | application that renders the components | imports the packages and their stylesheet |  |  |
| Coding agent | servizio o API | external |  |  | An AI coding assistant that reads the docs through the agent API, the LLM text routes and Markdown pages, and runs the installed skill scripts. |  | `[{"at": "apps/docs/src/app/api/agent/route.ts:8", "has": "Public, read-only HeroUI documentation API for coding agents."}]` |  | apps/docs/src/app/api/agent/route.ts:8, apps/docs/skills/install.sh:3 | piattaforma di integrazione | reader of the documentation on a developer's behalf | HTTP requests to the public read-only routes; runs skill scripts |  |  |
| Project files | filesystem | external |  |  | The skills folders of a developer's machine or project (.claude/skills and others) where the install script unpacks a skill. |  | `[{"at": "apps/docs/skills/install.sh:51", "has": "tar xz -C \"$target_dir\""}]` |  | apps/docs/skills/install.sh:51 |  |  |  |  |  |
| Build output folders | filesystem | external |  |  | Untracked outputs: dist of the two packages, packages/react/docs, bundle sizes, storybook-static, .next and .source of the site. |  | `[{"at": "turbo.json:28", "has": "\"dist/**\""}]` |  | turbo.json:28, packages/react/scripts/build.mjs:13 |  |  |  |  |  |
| Skill tarballs | filesystem | external |  |  | apps/docs/public/skills, the untracked tar.gz of each skill that the build writes and the skills route serves. |  | `[{"at": "apps/docs/scripts/build-skills.mjs:15", "has": "../public/skills"}]` |  | apps/docs/scripts/build-skills.mjs:15 |  |  |  |  |  |
| Vercel | servizio o API | external |  |  | The platform that builds and hosts the documentation site from GitHub and reports deployments back to the repository. |  | `[{"at": "vercel.json:3", "has": "\"github\""}]` |  | vercel.json:3, .github/workflows/trigger-mcp-extraction.yml:6 | provider | hosting of the documentation site | Git integration and deployment events | vercel |  |
| Vercel Analytics | servizio o API | external |  |  | Page view analytics of the site. |  | `[{"at": "apps/docs/src/app/[lang]/layout.tsx:78", "has": "<Analytics />"}]` |  | apps/docs/src/app/[lang]/layout.tsx:4 | provider | page view analytics | client script in the root layout | vercel.analytics |  |
| Plausible | servizio o API | external |  |  | HeroUI's self-hosted Plausible that counts pageviews, outbound clicks and downloads on heroui.com. |  | `[{"at": "apps/docs/src/components/plausible-analytics.tsx:41", "has": "init({"}]` |  | apps/docs/src/components/plausible-analytics.tsx:3 | provider | cookieless page analytics | tracker initialised in the browser | plausible |  |
| PostHog | servizio o API | external |  |  | Product analytics that records each skill installation in production. |  | `[{"at": "apps/docs/src/libs/posthog.ts:26", "has": "posthog.capture({"}]` |  | apps/docs/src/libs/posthog.ts:1 | provider | product event analytics | server-side SDK capture | posthog |  |
| Loops | servizio o API | external |  |  | The e-mail platform that holds the newsletter contacts. |  | `[{"at": "apps/docs/src/app/api/newsletter/route.ts:22", "has": "/contacts/create"}]` |  | apps/docs/src/app/api/newsletter/route.ts:14 | provider | newsletter contacts | REST API calls with an API key | loops |  |
| Featurebase | servizio o API | external |  |  | The changelog and feedback service whose changelog subscribers the site adds. |  | `[{"at": "apps/docs/src/app/api/changelog/route.ts:22", "has": "/changelog/subscribers"}]` |  | apps/docs/src/app/api/changelog/route.ts:14 | provider | changelog subscriptions | REST API calls with an API key |  |  |
| HeroUI Agent | servizio o API | external |  |  | HeroUI's hosted AI agent service behind the @heroui/agent SDK, which issues tokens and runs the docs agent conversations. |  | `[{"at": "apps/docs/src/app/api/heroui-agent/auth-token/route.ts:1", "has": "@heroui/agent/server"}]` |  | apps/docs/src/app/api/heroui-agent/auth-token/route.ts:1, apps/docs/src/components/ai/heroui-docs-agent.tsx:8 | provider | AI assistant of the documentation | server SDK for tokens, client SDK for the conversation |  |  |
| HeroUI Pro | servizio o API | external |  |  | The site of HeroUI's paid components, whose catalogue and prices the docs show. |  | `[{"at": "apps/docs/src/lib/pro-components.ts:57", "has": "/docs/api/pro-components"}]` |  | apps/docs/src/lib/pro-components.ts:34, apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:28 | piattaforma di integrazione | source of the Pro component catalogue and prices | HTTP fetches from the server layout and the browser |  |  |
| HeroUI MCP API | servizio o API | unseen |  |  | The MCP servers and data API of HeroUI React and Native that the skill scripts read and that re-extract the docs after a deployment. |  | `[{"at": "apps/docs/src/lib/agent-discovery.ts:31", "has": "https://mcp-api.heroui.com"}, {"at": ".github/workflows/trigger-mcp-extraction.yml:21", "has": "heroui-inc/heroui-mcp"}]` |  |  |  |  |  |  | the heroui-inc/heroui-mcp repository, served at mcp-api.heroui.com and native-mcp-api.heroui.com |
| Website app | applicazione | unseen |  |  | The app that serves heroui.com and routes every path it does not own to this documentation site (Next.js multi-zones). |  | `[{"at": "apps/docs/next.config.ts:34", "has": "heroui.com is served by the website app"}]` |  |  |  |  |  |  | the heroui.com website app, outside this repository (the landing of heroui-inc/heroui-pro) |
| Native showcase app | applicazione | unseen |  |  | The mobile app that opens /docs/native-showcase/components links through universal links. |  | `[{"at": "apps/docs/public/.well-known/apple-app-site-association:5", "has": "com.herouinative.app"}]` |  |  |  |  |  |  | the HeroUI Native showcase mobile app, outside this repository |
| GitHub | servizio o API | external |  |  | The repository host: its API gives stars and PR contributors to the site, it starts the workflows and holds the releases. |  | `[{"at": "apps/docs/src/utils/constants.ts:5", "has": "https://api.github.com"}]` |  | apps/docs/src/utils/constants.ts:5, .github/workflows/QA.yaml:4 | provider | code hosting, repository API and releases | REST API fetches; repository events; release creation | github |  |
| Github Actions | servizio o API | external |  |  | The CI service that runs the three workflows. |  | `[{"at": ".github/workflows/QA.yaml:18", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/QA.yaml:18 | provider | continuous integration | workflow files run on GitHub's runners | github.actions |  |
| npm registry | servizio o API | external |  |  | The package registry where @heroui/styles and @heroui/react are published. |  | `[{"at": ".github/workflows/release.yml:75", "has": "npm publish"}]` |  | .github/workflows/release.yml:52 | provider | package registry | npm publish from the release workflow | npm |  |
| pkg.pr.new | servizio o API | external |  |  | The service that publishes installable preview builds of a pull request. |  | `[{"at": ".github/workflows/QA.yaml:95", "has": "pnpx pkg-pr-new publish --pnpm './packages/styles' './packages/react'"}]` |  | .github/workflows/QA.yaml:95 | provider | preview releases of pull requests | pkg-pr-new CLI from the QA workflow |  |  |
| DigitalOcean Spaces | servizio o API | external |  |  | The object storage CDN of HeroUI's images (avatars, hero images) that pages and demos display. |  | `[{"at": "apps/docs/next.config.ts:103", "has": "heroui-assets.nyc3.cdn.digitaloceanspaces.com"}]` |  | apps/docs/next.config.ts:103 | provider | image hosting | remote images through the Next.js image optimizer | digitalocean |  |
| Google Fonts | servizio o API | external |  |  | The font service from which next/font takes Inter and Geist Mono at build time. |  | `[{"at": "apps/docs/src/app/[lang]/layout.tsx:7", "has": "next/font/google"}]` |  | apps/docs/src/app/[lang]/layout.tsx:7 | provider | web fonts | next/font/google download at build | google |  |
| SWAPI | servizio o API | external |  |  | A public Star Wars API that the asynchronous autocomplete and combo box demos query. |  | `[{"at": "apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14", "has": "swapi.py4e.com"}]` |  | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14 | piattaforma di integrazione | sample data of asynchronous demos | fetch from the browser |  |  |
| PokeAPI | servizio o API | external |  |  | A public Pokémon API that the asynchronous select demo pages through. |  | `[{"at": "apps/docs/src/demos/en/select/asynchronous-loading.tsx:14", "has": "pokeapi.co"}]` |  | apps/docs/src/demos/en/select/asynchronous-loading.tsx:14 | piattaforma di integrazione | sample data of asynchronous demos | fetch from the browser |  |  |

## 4. Flows

### Component rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Components, Component style variants, Component CSS, Default theme, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Caller application | a React tree renders a HeroUI component |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | styled, accessible elements on the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Components | component props and children | chiama | packages/react/package.json:31 | "import": "./src/index.ts" |
| 2 | Components | Component style variants | variant props (size, variant, state) | chiama | packages/react/src/components/button/button.tsx:48 | buttonVariants({ |
| 3 | Caller application | Component CSS | the @heroui/styles stylesheet import | usa | packages/styles/package.json:19 | "style": "./index.css" |
| 4 | Default theme | Component CSS | theme variables in the theme layer | legge | packages/styles/index.css:18 | ./themes/default/index.css |
| 5 | Components | Browser | accessible DOM elements with the recipe's class names | scrive | packages/react/src/components/button/button.tsx:59 | <ButtonPrimitive |
| 6 | Component CSS | Browser | class rules of the components | trasferisce | packages/styles/components/button.css:4 | .button { |

### Documentation reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Browser, Website app, Request proxy, Documentation pages, Documentation content, Component demos, Components, DigitalOcean Spaces |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | opens a documentation address |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Browser | the documentation page with its component previews |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Browser | address of a documentation page | attiva | apps/docs/src/proxy.ts:94 | const {pathname} = request.nextUrl; |
| 2 | Browser | Website app | request to heroui.com | chiama | apps/docs/next.config.ts:34 | heroui.com is served by the website app |
| 3 | Website app | Request proxy | a path the website app does not own | chiama | apps/docs/next.config.ts:35 | Next.js multi-zones |
| 4 | Request proxy | Documentation pages | redirect to the locale-prefixed page | chiama | apps/docs/src/proxy.ts:160 | NextResponse.redirect(url |
| 5 | Documentation content | Documentation pages | the compiled MDX page and its metadata | legge | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx:63 | source.getPage(params.slug, params.lang) |
| 6 | Component demos | Documentation pages | the demo component of a preview | legge | apps/docs/src/components/component-preview.tsx:47 | getDemo(name, locale) |
| 7 | Component demos | Components | component props of the demo | chiama | apps/docs/src/demos/en/button/basic.tsx:5 | import {Button} from "@heroui/react"; |
| 8 | DigitalOcean Spaces | Documentation pages | images of pages and demos | legge | apps/docs/next.config.ts:103 | heroui-assets.nyc3.cdn.digitaloceanspaces.com |
| 9 | Documentation pages | Browser | the rendered page with live previews | trasferisce | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx:60 | export default async function Page |

### Documentation search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Search dialog, Search route, Documentation content |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor types in the search dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Search dialog | the matching pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Search dialog | ⌘K and the typed query | attiva | apps/docs/src/components/search-dialog.tsx:197 | export default function CustomSearchDialog |
| 2 | Search dialog | Search route | query, locale and framework tag | chiama | apps/docs/src/components/search-dialog.tsx:218 | type: "fetch" |
| 3 | Documentation content | Search route | titles, descriptions and structured data of every page | legge | apps/docs/src/app/api/search/route.ts:8 | source.getLanguages() |

### Docs agent conversation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Docs agent, Agent token route, HeroUI Agent, Docs agent API, Documentation content |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor opens the agent and asks a question |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Docs agent | the agent's answer in the sidebar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Docs agent | ⌘I or the navbar AI button | attiva | apps/docs/src/components/ai/heroui-docs-agent.tsx:76 | event.key.toLowerCase() !== "i" |
| 2 | Docs agent | Agent token route | anonymous visitor id and agent id | chiama | apps/docs/src/components/ai/heroui-docs-agent.tsx:26 | fetch("/api/heroui-agent/auth-token" |
| 3 | Agent token route | HeroUI Agent | agent id and anonymous identity, with the agent API key | chiama | apps/docs/src/app/api/heroui-agent/auth-token/route.ts:39 | createAuthToken( |
| 4 | Docs agent | HeroUI Agent | the conversation, page context and client tools | chiama | apps/docs/src/components/ai/heroui-docs-agent.tsx:89 | <HeroUIAgent |
| 5 | Docs agent | Docs agent API | search queries and page URLs of the client tools | chiama | apps/docs/src/components/ai/docs-agent-tools.ts:479 | /api/agent/search?q= |
| 6 | Documentation content | Docs agent API | pages and their Markdown | legge | apps/docs/src/lib/agent-api.ts:90 | source.getPages(locale) |

### Newsletter subscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Browser, Newsletter form, Newsletter routes, Loops |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor submits the newsletter form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Loops | the contact exists in the newsletter list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Newsletter form | the submitted e-mail | attiva | apps/docs/src/components/newsletter-form.tsx:106 | onSubmit={handleSubmit} |
| 2 | Newsletter form | Newsletter routes | e-mail and source | chiama | apps/docs/src/components/newsletter-form.tsx:58 | fetch("/api/newsletter" |
| 3 | Newsletter routes | Loops | a new contact with e-mail and source | chiama | apps/docs/src/app/api/newsletter/route.ts:22 | /contacts/create |

### Changelog subscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Newsletter routes, Featurebase |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Newsletter routes | POST /api/changelog with an e-mail |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Featurebase | the e-mail is subscribed to the changelog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Newsletter routes | Featurebase | the e-mail as a changelog subscriber | chiama | apps/docs/src/app/api/changelog/route.ts:22 | /changelog/subscribers |

### Theme building

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Theme builder, Components, Browser preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor changes a control of the theme builder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Browser | the themed preview and its CSS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Theme builder | colour, radius and font choices kept in the URL | attiva | apps/docs/src/app/[lang]/themes/hooks/use-variables-state.ts:15 | useQueryStates( |
| 2 | Theme builder | Components | preview components under the edited variables | chiama | apps/docs/src/app/[lang]/themes/components/theme-builder-content.tsx:3 | import {ScrollShadow} from "@heroui/react"; |
| 3 | Theme builder | Browser preferences | custom fonts | scrive | apps/docs/src/app/[lang]/themes/hooks/use-custom-fonts.ts:65 | localStorage.setItem(CUSTOM_FONTS_STORAGE_KEY |
| 4 | Theme builder | Browser | the generated CSS variables to copy | trasferisce | apps/docs/src/app/[lang]/themes/components/theme-code-panel.tsx:13 | useVariablesState() |

### Design theme selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Documentation pages, Browser preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor picks a design theme |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Documentation pages | the site shows the chosen theme on every visit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Documentation pages | the chosen design theme | attiva | apps/docs/src/components/design-theme-selector.tsx:98 | onSelectionChange={handleSelect} |
| 2 | Documentation pages | Browser preferences | design theme id | scrive | apps/docs/src/utils/design-theme.ts:35 | window.localStorage.setItem(DESIGN_THEME_STORAGE_KEY, themeId) |
| 3 | Browser preferences | Documentation pages | the stored theme, applied before the first paint | legge | apps/docs/src/components/design-theme-script.tsx:16 | localStorage.getItem( |

### Default theme values

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Default theme, Theme builder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Default theme | a variable of the default theme changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme builder | its copied defaults must change with it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Default theme | Theme builder | the default theme's colour values and formulas | stessa informazione | apps/docs/src/app/[lang]/themes/utils/generate-theme-colors.ts:10 | packages/styles/themes/default/variables.css |

### Documentation export for language models

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Coding agent, Request proxy, LLM text routes, Documentation content, Component demos |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Coding agent | GET /llms.txt, /llms.mdx/... or a page with Accept: text/markdown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Coding agent | the documentation as plain text or Markdown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agent | LLM text routes | GET /llms.txt, /llms-full.txt or a page's .mdx | chiama | apps/docs/src/app/llms.txt/route.ts:20 | export async function GET() |
| 2 | Coding agent | Request proxy | a page request that accepts Markdown | chiama | apps/docs/src/proxy.ts:122 | acceptsMarkdown(request) |
| 3 | Request proxy | LLM text routes | rewrite to /agent-markdown with the page path | chiama | apps/docs/src/proxy.ts:126 | url.pathname = "/agent-markdown"; |
| 4 | Documentation content | LLM text routes | every page | legge | apps/docs/src/app/llms-full.txt/route.ts:9 | source.getPages() |
| 5 | Component demos | LLM text routes | the source of each demo a page shows | legge | apps/docs/src/lib/get-llm-text.ts:153 | getDemo(demoName, lang) |

### Documentation lookup through the agent API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Coding agent, Agent discovery routes, Docs agent API, Documentation content |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Coding agent | GET /api/agent/search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Coding agent | JSON results or one page as Markdown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agent | Agent discovery routes | GET /openapi.json and the well-known catalogue | chiama | apps/docs/src/app/openapi.json/route.ts:7 | export function GET(request: Request) |
| 2 | Coding agent | Docs agent API | GET /api/agent/search?q= and /api/agent/page?url= | chiama | apps/docs/src/app/api/agent/search/route.ts:9 | export async function GET(request: NextRequest) |
| 3 | Documentation content | Docs agent API | pages of the requested platform and locale | legge | apps/docs/src/lib/agent-api.ts:147 | source.getPage(slug, locale) |

### Skill installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Skill distribution routes, PostHog, Skill tarballs, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | curl -sSL https://heroui.com/install \| bash -s [skill] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | the skill in the agent's skills folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Skill distribution routes | curl of /install piped to bash | chiama | apps/docs/skills/install.sh:3 | curl -sSL https://heroui.com/install \| bash |
| 2 | Skill distribution routes | PostHog | heroui_skill_installed with location, referer and user agent | chiama | apps/docs/src/app/install/route.ts:13 | await captureEvent({ |
| 3 | Skill tarballs | Skill distribution routes | the skill's tar.gz | legge | apps/docs/src/app/skills/[skill]/route.ts:50 | fs.readFileSync(tarFilePath) |
| 4 | Skill distribution routes | Project files | the unpacked skill | scrive | apps/docs/skills/install.sh:51 | tar xz -C "$target_dir" |

### Skill documentation lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Coding agent, Agent skills, HeroUI MCP API, LLM text routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Coding agent | runs a script of an installed skill |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Agent skills | component documentation printed for the agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Coding agent | Agent skills | a skill script with a component name | attiva | skills/heroui-react/scripts/get_component_docs.mjs:20 | HEROUI_API_BASE |
| 2 | Agent skills | HeroUI MCP API | requests for component docs, source, styles and theme | chiama | skills/heroui-react/scripts/get_component_docs.mjs:85 | fetch(url, options) |
| 3 | Agent skills | LLM text routes | GET /native/llms.txt as a fallback list | chiama | skills/heroui-native/scripts/list_components.mjs:48 | fetch(LLMS_TXT_URL |

### Pro component promotion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Documentation site, Home page, HeroUI Pro, Search dialog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation site | a page request renders the root layout |
| rotta | Home page | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Search dialog | Pro components among the results |
| value shown | Home page | the Pro banner with prices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation site | HeroUI Pro | request for the Pro component catalogue | chiama | apps/docs/src/lib/pro-components.ts:57 | /docs/api/pro-components |
| 2 | Documentation site | Search dialog | Pro components as search items | trasferisce | apps/docs/src/app/[lang]/layout.tsx:72 | proComponents={proComponents} |
| 3 | Home page | HeroUI Pro | request for the current prices | chiama | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:47 | /api/prices |

### Repository statistics display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Documentation pages, GitHub, Browser preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation pages | a page with the GitHub link is shown |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Documentation pages | the star count beside the GitHub link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser preferences | Documentation pages | cached repository data | legge | apps/docs/src/components/github-link.tsx:26 | localStorage.getItem(cacheKey) |
| 2 | Documentation pages | GitHub | GET /repos/{repo} | chiama | apps/docs/src/components/github-link.tsx:175 | fetch(`${GITHUB_API_URL}/repos/${currentRepo}`) |
| 3 | Documentation pages | Browser preferences | the star count with its time | scrive | apps/docs/src/components/github-link.tsx:58 | localStorage.setItem(cacheKey |

### Asynchronous demo loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Component demos, SWAPI, PokeAPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor types in an asynchronous demo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Component demos | the loaded options |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Component demos | filter text or a scroll to the end of the list | attiva | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14 | filterText |
| 2 | Component demos | SWAPI | people search | chiama | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14 | swapi.py4e.com/api/people/?search= |
| 3 | Component demos | PokeAPI | next page of Pokémon | chiama | apps/docs/src/demos/en/select/asynchronous-loading.tsx:14 | pokeapi.co/api/v2/pokemon |

### Page view analytics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Documentation site, Plausible, Vercel Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser | a visitor opens or navigates a page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plausible | the visit counted |
| state change | Vercel Analytics | the visit counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Documentation site | a page view | attiva | apps/docs/src/app/[lang]/layout.tsx:79 | <PlausibleAnalytics /> |
| 2 | Documentation site | Plausible | pageviews, outbound clicks and downloads on heroui.com | chiama | apps/docs/src/components/plausible-analytics.tsx:41 | init({ |
| 3 | Documentation site | Vercel Analytics | page views | chiama | apps/docs/src/app/[lang]/layout.tsx:78 | <Analytics /> |

### Component story browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Storybook, Components, Component CSS, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm dev |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Browser | the stories of the components |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Storybook | pnpm dev | attiva | package.json:16 | turbo dev --filter=@heroui/storybook |
| 2 | Components | Storybook | the stories of every component | legge | packages/storybook/.storybook/main.ts:19 | ../../react/src/**/*.stories.@(ts\|tsx) |
| 3 | Component CSS | Storybook | the HeroUI stylesheet | legge | packages/storybook/styles/globals.css:1 | @import "@heroui/styles"; |
| 4 | Storybook | Browser | the story canvas on 127.0.0.1:6006 | trasferisce | packages/storybook/package.json:7 | --port 6006 |

### Component scaffolding

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Library build scripts, Components |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm --filter @heroui/react add:component |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Components | a new component folder exported from the index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Library build scripts | pnpm add:component with a name | attiva | packages/react/package.json:52 | node scripts/add-component.mjs |
| 2 | Library build scripts | Components | component, styles, stories and index files | scrive | packages/react/scripts/add-component.mjs:128 | fs.writeFile(path.join(componentDir |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Workspace tasks, Library build scripts, Styles build scripts, Components, Component CSS, Build output folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build output folders | the built packages in dist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace tasks | pnpm build | attiva | package.json:18 | turbo build --filter=@heroui/styles --filter=@heroui/react |
| 2 | Workspace tasks | Styles build scripts | build of @heroui/styles | chiama | packages/styles/package.json:51 | node scripts/build.mjs --tsc |
| 3 | Workspace tasks | Library build scripts | build of @heroui/react after its dependency | chiama | packages/react/package.json:49 | node scripts/build.mjs --tsc |
| 4 | Components | Library build scripts | one entry per component folder | legge | packages/react/rollup.config.mjs:33 | src/components/${dir}/index.ts |
| 5 | Component CSS | Styles build scripts | the CSS folders to copy | legge | packages/styles/scripts/copy-css.mjs:60 | const directories = ["base", "components", "themes", "utilities", "variants"]; |
| 6 | Library build scripts | Build output folders | dist bundles, styles.css, declarations and bundle sizes | scrive | packages/react/scripts/build.mjs:22 | rollup -c rollup.config.mjs |
| 7 | Styles build scripts | Build output folders | dist modules, CSS and heroui.min.css | scrive | packages/styles/scripts/build.mjs:36 | dist/heroui.min.css |

### Documentation site build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Workspace tasks, Docs build scripts, Agent skills, Skill tarballs, Documentation site, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm build:docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Skill tarballs | the skill tarballs served by the site |
| state change | Documentation site | the built site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace tasks | pnpm build:docs | attiva | package.json:19 | turbo build --filter=@heroui/docs |
| 2 | Workspace tasks | Docs build scripts | the prebuild script of the site | chiama | apps/docs/package.json:9 | "prebuild" |
| 3 | Agent skills | Docs build scripts | each skill folder | legge | apps/docs/scripts/build-skills.mjs:14 | path.join(repoRoot, "..", "skills") |
| 4 | Docs build scripts | Skill tarballs | one tar.gz per skill | scrive | apps/docs/scripts/build-skills.mjs:35 | file: outputFile |
| 5 | Docs build scripts | Documentation site | the theme preset CSS | scrive | apps/docs/scripts/build-theme-presets.mjs:493 | writeFileSync(OUTPUT, css) |
| 6 | Google Fonts | Documentation site | Inter and Geist Mono | legge | apps/docs/src/app/[lang]/layout.tsx:25 | const inter = Inter({ |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Quality workflow, Workspace tasks, Library tests, Test harness, Components, pkg.pr.new |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | pull request opened or updated |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Quality workflow | the checks' verdict |
| state change | pkg.pr.new | installable preview packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Quality workflow | a pull request to canary, v3, beta or rc branches | attiva | .github/workflows/QA.yaml:4 | pull_request: |
| 2 | Quality workflow | Workspace tasks | pnpm build, lint and typecheck | chiama | .github/workflows/QA.yaml:27 | run: pnpm build |
| 3 | Quality workflow | Library tests | pnpm test:browser and test:coverage | chiama | .github/workflows/QA.yaml:59 | run: pnpm test:browser |
| 4 | Test harness | Library tests | jsdom and Playwright configurations and helpers | legge | packages/react/vitest.config.ts:4 | @heroui/testing/configs/browser |
| 5 | Library tests | Components | rendered components and user events | chiama | packages/react/tests/components/button/button.test.tsx:3 | import {Button} from "@/components/button"; |
| 6 | Quality workflow | pkg.pr.new | preview packages of styles and react | scrive | .github/workflows/QA.yaml:95 | pkg-pr-new publish |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Release workflow, Workspace tasks, Docs tests, Library build scripts, Documentation content, npm registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | a v* tag is pushed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm registry | the new versions published |
| state change | GitHub | the GitHub release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Release workflow | a pushed v* tag | attiva | .github/workflows/release.yml:6 | "v*" |
| 2 | Release workflow | Workspace tasks | pnpm lint, typecheck, test and build | chiama | .github/workflows/release.yml:43 | run: pnpm test |
| 3 | Workspace tasks | Docs tests | the test task of the site | chiama | apps/docs/package.json:12 | "test": "vitest run" |
| 4 | Release workflow | Library build scripts | pnpm pack, whose prepack writes the agent docs and rewrites the exports | chiama | .github/workflows/release.yml:83 | pnpm pack --pack-destination |
| 5 | Documentation content | Library build scripts | React documentation pages for packages/react/docs | legge | packages/react/scripts/build-docs.mjs:18 | content/docs/en/react |
| 6 | Release workflow | GitHub | a release with the changelog since the previous tag | scrive | .github/workflows/release.yml:63 | npx changelogithub |
| 7 | Release workflow | npm registry | the @heroui/styles then @heroui/react tarballs | scrive | .github/workflows/release.yml:84 | npm publish |

### Documentation extraction after deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Vercel, MCP extraction trigger, HeroUI MCP API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Vercel | repository_dispatch of a deployment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | HeroUI MCP API | the docs extraction starts in heroui-mcp |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vercel | MCP extraction trigger | deployment success or promotion of the v3 branch | attiva | .github/workflows/trigger-mcp-extraction.yml:6 | vercel.deployment.success |
| 2 | MCP extraction trigger | HeroUI MCP API | native-docs-deployed and react-docs-deployed dispatches with the deployment URL | chiama | .github/workflows/trigger-mcp-extraction.yml:21 | repository: heroui-inc/heroui-mcp |

### Commit checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Git hooks, Code standards |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | git commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Git hooks | fixed staged files or a refused commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Git hooks | git commit | attiva | .husky/pre-commit:1 | pnpm lint-staged |
| 2 | Code standards | Git hooks | the ESLint rules lint-staged applies | legge | eslint.config.mjs:1 | @heroui/standard/eslint/base.mjs |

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
| npm-package | packages/styles | packages/styles/package.json |
| npm-package | packages/storybook | packages/storybook/package.json |
| npm-package | packages/testing | packages/testing/package.json |
| npm-package | packages/standard | packages/standard/package.json |
| npm-package | apps/docs | apps/docs/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heroui | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml | javascript, yaml, json, shell | `[{"tool": "node", "version": "v22.22.2", "declared_in": ".nvmrc:1"}, {"tool": "node", "version": "^22.22.2 \|\| ^24.15.0 \|\| >=26.0.0", "declared_in": "package.json:104"}, {"tool": "pnpm", "version": ">=10.x", "declared_in": "package.json:105"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "package.json:107"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/release.yml:51"}]` | pnpm workspace, turborepo, husky, lint-staged, commitlint, eslint, prettier, bumpp, dotenv-cli, github.actions, pkg-pr-new, changelogithub, vercel | the private root of the workspace: it forwards dev, build, lint, typecheck and test to Turborepo filtered to members, and holds the Git hooks and the workflows | Root of the pnpm and Turborepo workspace: shared scripts for build, test, lint, typecheck and release. |  |
| @heroui/react | module | library |  | no | packages/react | pnpm | packages/react/package.json | pnpm-lock.yaml | typescript, tsx, css, javascript |  | react, react-aria-components, react-aria, react-stately, tailwind-variants, tailwind, input-otp, radix-ui avatar, rollup, babel, clean-package, vitest, jsdom, playwright, testing-library | published; exports point at src/index.ts until clean-package rewrites them at pack | The HeroUI React component library, built on React Aria Components and styled with Tailwind CSS v4. |  |
| @heroui/styles | module | library |  | no | packages/styles | pnpm | packages/styles/package.json | pnpm-lock.yaml | css, typescript, javascript |  | tailwind, tailwind-variants, tw-animate-css, rollup, tailwindcss cli, clean-package | published; CSS layers, the default theme and one tailwind-variants recipe per component | HeroUI core styles, Tailwind plugin and tailwind-variants recipes of the components. |  |
| @heroui/storybook | support | example |  | no | packages/storybook | pnpm | packages/storybook/package.json | pnpm-lock.yaml | typescript, tsx, css, mdx, html |  | storybook, vite, react, tailwind, react-scan, culori, apcach |  | Storybook catalog of the HeroUI components and their stories. | `{"command": "storybook dev --host 127.0.0.1 --port 6006 --no-open", "declared_in": "packages/storybook/package.json:7", "port": 6006}` |
| @heroui/testing | support | test |  | no | packages/testing | pnpm | packages/testing/package.json | pnpm-lock.yaml | typescript, javascript |  | vitest, jsdom, playwright, testing-library, react-aria test-utils | private: Vitest configurations, setup files and helpers that @heroui/react's tests import | Shared Vitest configurations and test helpers used by the component tests. |  |
| @heroui/standard | support | config |  | no | packages/standard | pnpm | packages/standard/package.json | pnpm-lock.yaml | javascript, json |  | eslint, prettier, typescript | private and without exports: its files are reached by path | Shared ESLint, Prettier and TypeScript configuration of the workspace. |  |
| @heroui/docs | support | docs |  | no | apps/docs | pnpm | apps/docs/package.json | pnpm-lock.yaml | typescript, tsx, mdx, css, javascript, json, shell |  | nextjs, react, fumadocs, tailwind, zod, t3-env, shiki, motion, nuqs, posthog, plausible, vercel-analytics, heroui-agent, vitest |  | The Next.js documentation site of HeroUI, with its docs agent API and LLM text routes. | `{"command": "next dev", "declared_in": "apps/docs/package.json:8", "port": 3000}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | heroui | @heroui/standard | package.json:57 | eslint.config.mjs:1 | workspace dependency |
| dependency | @heroui/react | @heroui/styles | packages/react/package.json:66 | packages/react/src/components/button/button.tsx:6 | workspace dependency |
| dependency | @heroui/react | @heroui/standard | packages/react/package.json:75 | packages/react/tsconfig.json:3 | workspace dependency |
| dependency | @heroui/react | @heroui/testing | packages/react/package.json:76 | packages/react/vitest.config.ts:4 | workspace dependency |
| assets | @heroui/react | @heroui/docs | packages/react/scripts/build-docs.mjs:17 | packages/react/scripts/build-docs.mjs:18 | build reads files |
| dependency | @heroui/styles | @heroui/standard | packages/styles/package.json:69 | packages/styles/tsconfig.json:3 | workspace dependency |
| dependency | @heroui/storybook | @heroui/react | packages/storybook/package.json:15 | packages/storybook/.storybook/main.ts:19 | workspace dependency |
| dependency | @heroui/storybook | @heroui/styles | packages/storybook/package.json:16 | packages/storybook/styles/globals.css:1 | workspace dependency |
| dependency | @heroui/storybook | @heroui/standard | packages/storybook/package.json:27 | packages/storybook/tsconfig.json:3 | workspace dependency |
| dependency | @heroui/testing | @heroui/standard | packages/testing/package.json:38 | packages/testing/tsconfig.json:3 | workspace dependency |
| dependency | @heroui/docs | @heroui/react | apps/docs/package.json:28, apps/docs/next.config.ts:142 | apps/docs/src/demos/en/button/basic.tsx:5 | workspace dependency |
| dependency | @heroui/docs | @heroui/react | apps/docs/src/utils/version.ts:1 | apps/docs/src/utils/version.ts:1 | relative source import |
| dependency | @heroui/docs | @heroui/styles | apps/docs/package.json:73 | apps/docs/src/app/global.css:8 | workspace dependency |
| dependency | @heroui/docs | @heroui/standard | apps/docs/package.json:72 | apps/docs/tsconfig.json:3 | workspace dependency |

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
| Vercel | servizio o API | vercel.json:3, .github/workflows/trigger-mcp-extraction.yml:6 | vercel | .github/workflows/trigger-mcp-extraction.yml |  |
| Vercel Analytics | servizio o API | apps/docs/package.json:39 | vercel.analytics | apps/docs/src/app/[lang]/layout.tsx:78 |  |
| Plausible | servizio o API | apps/docs/package.json:33 | plausible | apps/docs/src/components/plausible-analytics.tsx:41 |  |
| PostHog | servizio o API | apps/docs/package.json:57, apps/docs/env.ts:9 | posthog | apps/docs/src/libs/posthog.ts::captureEvent |  |
| Loops | servizio o API | apps/docs/src/app/api/newsletter/route.ts:14, apps/docs/env.ts:22 | loops | apps/docs/src/app/api/newsletter/route.ts::POST |  |
| Featurebase | servizio o API | apps/docs/src/app/api/changelog/route.ts:14, apps/docs/env.ts:19 |  | apps/docs/src/app/api/changelog/route.ts::POST |  |
| HeroUI Agent | servizio o API | apps/docs/package.json:27 |  | apps/docs/src/app/api/heroui-agent/auth-token/route.ts::POST, apps/docs/src/components/ai/heroui-docs-agent.tsx:89 |  |
| HeroUI Pro | servizio o API | apps/docs/src/lib/pro-components.ts:34, apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:28 |  | apps/docs/src/lib/pro-components.ts:57, apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:47 |  |
| HeroUI MCP API | servizio o API | apps/docs/src/lib/agent-discovery.ts:31, apps/docs/src/lib/agent-discovery.ts:32, skills/heroui-react/scripts/get_component_docs.mjs:20, skills/heroui-native/scripts/get_component_docs.mjs:13 |  | skills/heroui-react/scripts, skills/heroui-native/scripts, apps/docs/test_skills_scripts.mjs | the heroui-inc/heroui-mcp project; the site only advertises it |
| GitHub | servizio o API | apps/docs/src/utils/constants.ts:5, skills/heroui-react/scripts/get_source.mjs:14 | github | apps/docs/src/components/github-link.tsx:175, apps/docs/src/components/pr-contributors.tsx:101, apps/docs/src/components/pr-contributors.tsx:126, skills/heroui-react/scripts/get_source.mjs:68, skills/heroui-react/scripts/get_styles.mjs:68, .github/workflows/release.yml:63, .github/workflows/trigger-mcp-extraction.yml:18 |  |
| Github Actions | servizio o API | .github/workflows/QA.yaml:1, .github/workflows/release.yml:1, .github/workflows/trigger-mcp-extraction.yml:1 | github.actions | .github/workflows/QA.yaml, .github/workflows/release.yml, .github/workflows/trigger-mcp-extraction.yml |  |
| npm | servizio o API | .github/workflows/release.yml:52, .github/common-actions/install/action.yml:18 | npm | .github/workflows/release.yml:75, .github/workflows/release.yml:84 |  |
| pkg.pr.new | servizio o API | .github/workflows/QA.yaml:95 |  | .github/workflows/QA.yaml:95 |  |
| DigitalOcean Spaces | servizio o API | apps/docs/next.config.ts:103 | digitalocean | apps/docs/src/components/demo/avatar-group-demo.tsx:5, apps/docs/src/components/native/image-hero-view.tsx:33 | 243 files of src and content name images on heroui-assets.nyc3.cdn.digitaloceanspaces.com |
| Google Fonts | servizio o API | apps/docs/src/app/[lang]/layout.tsx:7 | google | apps/docs/src/app/[lang]/layout.tsx:25, apps/docs/src/app/[lang]/layout.tsx:30 |  |
| SWAPI | servizio o API | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14 |  | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14, apps/docs/src/demos/en/combo-box/asynchronous-loading.tsx:26, apps/docs/src/demos/cn/autocomplete/asynchronous-filtering.tsx:14, apps/docs/src/demos/cn/combo-box/asynchronous-loading.tsx:26 |  |
| PokeAPI | servizio o API | apps/docs/src/demos/en/select/asynchronous-loading.tsx:14 |  | apps/docs/src/demos/en/select/asynchronous-loading.tsx:14, apps/docs/src/demos/cn/select/asynchronous-loading.tsx:14 |  |
| HeroUI migration docs deployment | servizio o API | skills/heroui-migration/scripts/get_migration_guide.mjs:16 |  | skills/heroui-migration/scripts/get_migration_guide.mjs:23, skills/heroui-migration/scripts/get_component_migration_guides.mjs:33, skills/heroui-migration/scripts/get_hooks_migration_guide.mjs:21, skills/heroui-migration/scripts/get_styling_migration_guide.mjs:21 | a Vercel preview deployment of a docs-migration branch of this site, overridable by HEROUI_MIGRATION_DOCS_BASE |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | middleware |
| --- | --- | --- | --- | --- | --- | --- | --- |
| page | @heroui/docs | GET | /[lang] | apps/docs/src/app/[lang]/(home)/page.tsx::HomePage | apps/docs/src/app/[lang]/(home)/page.tsx:11 | export default async function HomePage | apps/docs/src/proxy.ts::proxy |
| page | @heroui/docs | GET | /[lang]/about | apps/docs/src/app/[lang]/(home)/about/page.tsx::AboutPage | apps/docs/src/app/[lang]/(home)/about/page.tsx:12 | export default function AboutPage |  |
| page | @heroui/docs | GET | /[lang]/contact | apps/docs/src/app/[lang]/(home)/contact/page.tsx::ContactPage | apps/docs/src/app/[lang]/(home)/contact/page.tsx:12 | export default function ContactPage |  |
| page | @heroui/docs | GET | /[lang]/privacy | apps/docs/src/app/[lang]/(home)/privacy/page.tsx::PrivacyPage | apps/docs/src/app/[lang]/(home)/privacy/page.tsx:12 | export default function PrivacyPage |  |
| page | @heroui/docs | GET | /[lang]/docs/[[...slug]] | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx::Page | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx:60 | export default async function Page | apps/docs/src/proxy.ts::proxy |
| page | @heroui/docs | GET | /[lang]/themes | apps/docs/src/app/[lang]/themes/page.tsx::ThemeBuilderPage | apps/docs/src/app/[lang]/themes/page.tsx:58 | export default async function ThemeBuilderPage | apps/docs/src/proxy.ts::proxy |
| page | @heroui/docs | GET | /docs/native-showcase/components/[[...slug]] | apps/docs/src/app/docs/native-showcase/components/[[...slug]]/page.tsx::NativeShowcaseComponentsFallbackPage | apps/docs/src/app/docs/native-showcase/components/[[...slug]]/page.tsx:53 | export default NativeShowcaseComponentsFallbackPage |  |
| page | @heroui/docs | GET | /docs/native-showcase/privacy-policy | apps/docs/src/app/docs/native-showcase/privacy-policy/page.tsx::PrivacyPolicyPage | apps/docs/src/app/docs/native-showcase/privacy-policy/page.tsx:104 | export default PrivacyPolicyPage |  |
| route handler | @heroui/docs | GET | /api/search | apps/docs/src/app/api/search/route.ts::GET | apps/docs/src/app/api/search/route.ts:6 | export const {GET} = createI18nSearchAPI |  |
| route handler | @heroui/docs | POST | /api/newsletter | apps/docs/src/app/api/newsletter/route.ts::POST | apps/docs/src/app/api/newsletter/route.ts:5 | export async function POST |  |
| route handler | @heroui/docs | POST | /api/changelog | apps/docs/src/app/api/changelog/route.ts::POST | apps/docs/src/app/api/changelog/route.ts:5 | export async function POST |  |
| route handler | @heroui/docs | POST | /api/heroui-agent/auth-token | apps/docs/src/app/api/heroui-agent/auth-token/route.ts::POST | apps/docs/src/app/api/heroui-agent/auth-token/route.ts:8 | export async function POST |  |
| route handler | @heroui/docs | GET | /api/agent | apps/docs/src/app/api/agent/route.ts::GET | apps/docs/src/app/api/agent/route.ts:6 | export function GET() |  |
| route handler | @heroui/docs | GET | /api/agent/health | apps/docs/src/app/api/agent/health/route.ts::GET | apps/docs/src/app/api/agent/health/route.ts:6 | export async function GET() |  |
| route handler | @heroui/docs | GET | /api/agent/search | apps/docs/src/app/api/agent/search/route.ts::GET | apps/docs/src/app/api/agent/search/route.ts:9 | export async function GET |  |
| route handler | @heroui/docs | GET | /api/agent/page | apps/docs/src/app/api/agent/page/route.ts::GET | apps/docs/src/app/api/agent/page/route.ts:9 | export async function GET |  |
| route handler | @heroui/docs | DELETE | /api/agent/[...path] | apps/docs/src/app/api/agent/[...path]/route.ts::notFoundResponse | apps/docs/src/app/api/agent/[...path]/route.ts:15 | export const DELETE = notFoundResponse; |  |
| route handler | @heroui/docs | GET | /api/agent/[...path] | apps/docs/src/app/api/agent/[...path]/route.ts::notFoundResponse | apps/docs/src/app/api/agent/[...path]/route.ts:16 | export const GET = notFoundResponse; |  |
| route handler | @heroui/docs | PATCH | /api/agent/[...path] | apps/docs/src/app/api/agent/[...path]/route.ts::notFoundResponse | apps/docs/src/app/api/agent/[...path]/route.ts:17 | export const PATCH = notFoundResponse; |  |
| route handler | @heroui/docs | POST | /api/agent/[...path] | apps/docs/src/app/api/agent/[...path]/route.ts::notFoundResponse | apps/docs/src/app/api/agent/[...path]/route.ts:18 | export const POST = notFoundResponse; |  |
| route handler | @heroui/docs | PUT | /api/agent/[...path] | apps/docs/src/app/api/agent/[...path]/route.ts::notFoundResponse | apps/docs/src/app/api/agent/[...path]/route.ts:19 | export const PUT = notFoundResponse; |  |
| route handler | @heroui/docs | GET | /agent-markdown | apps/docs/src/app/agent-markdown/route.ts::GET | apps/docs/src/app/agent-markdown/route.ts:63 | export async function GET |  |
| route handler | @heroui/docs | HEAD | /agent-markdown | apps/docs/src/app/agent-markdown/route.ts::HEAD | apps/docs/src/app/agent-markdown/route.ts:67 | export async function HEAD |  |
| route handler | @heroui/docs | GET | /llms.txt | apps/docs/src/app/llms.txt/route.ts::GET | apps/docs/src/app/llms.txt/route.ts:20 | export async function GET() |  |
| route handler | @heroui/docs | GET | /llms-full.txt | apps/docs/src/app/llms-full.txt/route.ts::GET | apps/docs/src/app/llms-full.txt/route.ts:7 | export async function GET() |  |
| route handler | @heroui/docs | GET | /llms-components.txt | apps/docs/src/app/llms-components.txt/route.ts::GET | apps/docs/src/app/llms-components.txt/route.ts:7 | export async function GET() |  |
| route handler | @heroui/docs | GET | /llms-patterns.txt | apps/docs/src/app/llms-patterns.txt/route.ts::GET | apps/docs/src/app/llms-patterns.txt/route.ts:7 | export async function GET() |  |
| route handler | @heroui/docs | GET | /llms.mdx/[...slug] | apps/docs/src/app/llms.mdx/[...slug]/route.ts::GET | apps/docs/src/app/llms.mdx/[...slug]/route.ts:26 | export async function GET |  |
| route handler | @heroui/docs | GET | /llms-raw.mdx/[...slug] | apps/docs/src/app/llms-raw.mdx/[...slug]/route.ts::GET | apps/docs/src/app/llms-raw.mdx/[...slug]/route.ts:26 | export async function GET |  |
| route handler | @heroui/docs | GET | /react/llms.txt | apps/docs/src/app/react/llms.txt/route.ts::GET | apps/docs/src/app/react/llms.txt/route.ts:5 | createPlatformRouteHandler("react" |  |
| route handler | @heroui/docs | GET | /react/llms-full.txt | apps/docs/src/app/react/llms-full.txt/route.ts::GET | apps/docs/src/app/react/llms-full.txt/route.ts:5 | createPlatformRouteHandler("react" |  |
| route handler | @heroui/docs | GET | /react/llms-components.txt | apps/docs/src/app/react/llms-components.txt/route.ts::GET | apps/docs/src/app/react/llms-components.txt/route.ts:8 | createPlatformRouteHandler("react" |  |
| route handler | @heroui/docs | GET | /react/llms-patterns.txt | apps/docs/src/app/react/llms-patterns.txt/route.ts::GET | apps/docs/src/app/react/llms-patterns.txt/route.ts:5 | createPlatformRouteHandler("react" |  |
| route handler | @heroui/docs | GET | /native/llms.txt | apps/docs/src/app/native/llms.txt/route.ts::GET | apps/docs/src/app/native/llms.txt/route.ts:5 | createPlatformRouteHandler("native" |  |
| route handler | @heroui/docs | GET | /native/llms-full.txt | apps/docs/src/app/native/llms-full.txt/route.ts::GET | apps/docs/src/app/native/llms-full.txt/route.ts:5 | createPlatformRouteHandler("native" |  |
| route handler | @heroui/docs | GET | /native/llms-components.txt | apps/docs/src/app/native/llms-components.txt/route.ts::GET | apps/docs/src/app/native/llms-components.txt/route.ts:8 | createPlatformRouteHandler("native" |  |
| route handler | @heroui/docs | GET | /native/llms-patterns.txt | apps/docs/src/app/native/llms-patterns.txt/route.ts::GET | apps/docs/src/app/native/llms-patterns.txt/route.ts:5 | createPlatformRouteHandler("native" |  |
| route handler | @heroui/docs | GET | /openapi.json | apps/docs/src/app/openapi.json/route.ts::GET | apps/docs/src/app/openapi.json/route.ts:7 | export function GET |  |
| route handler | @heroui/docs | GET | /.well-known/api-catalog | apps/docs/src/app/.well-known/api-catalog/route.ts::GET | apps/docs/src/app/.well-known/api-catalog/route.ts:13 | export async function GET |  |
| route handler | @heroui/docs | GET | /.well-known/mcp | apps/docs/src/app/.well-known/mcp/route.ts::GET | apps/docs/src/app/.well-known/mcp/route.ts:7 | export function GET |  |
| route handler | @heroui/docs | GET | /.well-known/mcp/server-card.json | apps/docs/src/app/.well-known/mcp/server-card.json/route.ts::GET | apps/docs/src/app/.well-known/mcp/server-card.json/route.ts:7 | export function GET |  |
| route handler | @heroui/docs | GET | /.well-known/openapi/[api] | apps/docs/src/app/.well-known/openapi/[api]/route.ts::GET | apps/docs/src/app/.well-known/openapi/[api]/route.ts:7 | export async function GET |  |
| route handler | @heroui/docs | GET | /.well-known/jwks.json | apps/docs/src/app/.well-known/jwks.json/route.ts::GET | apps/docs/src/app/.well-known/jwks.json/route.ts:6 | export async function GET() |  |
| route handler | @heroui/docs | GET | /.well-known/oauth-authorization-server | apps/docs/src/app/.well-known/oauth-authorization-server/route.ts::GET | apps/docs/src/app/.well-known/oauth-authorization-server/route.ts:6 | export async function GET |  |
| route handler | @heroui/docs | GET | /.well-known/oauth-protected-resource | apps/docs/src/app/.well-known/oauth-protected-resource/route.ts::GET | apps/docs/src/app/.well-known/oauth-protected-resource/route.ts:6 | export async function GET |  |
| route handler | @heroui/docs | GET | /.well-known/openid-configuration | apps/docs/src/app/.well-known/openid-configuration/route.ts::GET | apps/docs/src/app/.well-known/openid-configuration/route.ts:6 | export async function GET |  |
| route handler | @heroui/docs | GET | /.well-known/agent-skills/index.json | apps/docs/src/app/.well-known/agent-skills/index.json/route.ts::GET | apps/docs/src/app/.well-known/agent-skills/index.json/route.ts:24 | export async function GET |  |
| route handler | @heroui/docs | GET | /install | apps/docs/src/app/install/route.ts::GET | apps/docs/src/app/install/route.ts:12 | export async function GET |  |
| route handler | @heroui/docs | GET | /skills/[skill] | apps/docs/src/app/skills/[skill]/route.ts::GET | apps/docs/src/app/skills/[skill]/route.ts:8 | export async function GET |  |
| route handler | @heroui/docs | GET | /og/[...slug] | apps/docs/src/app/og/[...slug]/route.tsx::GET | apps/docs/src/app/og/[...slug]/route.tsx:92 | export const GET = async |  |
| route handler | @heroui/docs | GET | /rss.xml | apps/docs/src/app/rss.xml/route.ts::GET | apps/docs/src/app/rss.xml/route.ts:5 | export const GET = async |  |
| route handler | @heroui/docs | GET | /robots.txt | apps/docs/src/app/robots.txt/route.ts::GET | apps/docs/src/app/robots.txt/route.ts:23 | export const GET = () => |  |
| metadata route | @heroui/docs | GET | /sitemap.xml | apps/docs/src/app/sitemap.ts::sitemap | apps/docs/src/app/sitemap.ts:41 | export default function sitemap() |  |
| metadata route | @heroui/docs | GET | /manifest.webmanifest | apps/docs/src/app/manifest.ts::manifest | apps/docs/src/app/manifest.ts:5 | export default function manifest() |  |

### page

| module | template | route | title | layout | rendered_by |
| --- | --- | --- | --- | --- | --- |
| @heroui/docs | apps/docs/src/app/[lang]/(home)/page.tsx | /[lang] | the home page | apps/docs/src/app/[lang]/(home)/layout.tsx | apps/docs/src/app/[lang]/(home)/page.tsx::HomePage |
| @heroui/docs | apps/docs/src/app/[lang]/(home)/about/page.tsx | /[lang]/about | About HeroUI | apps/docs/src/app/[lang]/(home)/layout.tsx | apps/docs/src/app/[lang]/(home)/about/page.tsx::AboutPage |
| @heroui/docs | apps/docs/src/app/[lang]/(home)/contact/page.tsx | /[lang]/contact | Contact HeroUI | apps/docs/src/app/[lang]/(home)/layout.tsx | apps/docs/src/app/[lang]/(home)/contact/page.tsx::ContactPage |
| @heroui/docs | apps/docs/src/app/[lang]/(home)/privacy/page.tsx | /[lang]/privacy | HeroUI Privacy | apps/docs/src/app/[lang]/(home)/layout.tsx | apps/docs/src/app/[lang]/(home)/privacy/page.tsx::PrivacyPage |
| @heroui/docs | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx | /[lang]/docs/[[...slug]] | the document's title | apps/docs/src/app/[lang]/docs/layout.tsx | apps/docs/src/app/[lang]/docs/[[...slug]]/page.tsx::Page |
| @heroui/docs | apps/docs/src/app/[lang]/themes/page.tsx | /[lang]/themes | the theme builder title of generateMetadata | apps/docs/src/app/[lang]/layout.tsx | apps/docs/src/app/[lang]/themes/page.tsx::ThemeBuilderPage |
| @heroui/docs | apps/docs/src/app/docs/native-showcase/components/[[...slug]]/page.tsx | /docs/native-showcase/components/[[...slug]] | Open in the native app \| HeroUI | apps/docs/src/app/docs/native-showcase/layout.tsx | apps/docs/src/app/docs/native-showcase/components/[[...slug]]/page.tsx::NativeShowcaseComponentsFallbackPage |
| @heroui/docs | apps/docs/src/app/docs/native-showcase/privacy-policy/page.tsx | /docs/native-showcase/privacy-policy | Privacy Policy \| the native app \| HeroUI | apps/docs/src/app/docs/native-showcase/layout.tsx | apps/docs/src/app/docs/native-showcase/privacy-policy/page.tsx::PrivacyPolicyPage |

### layout

| module | template | symbol | at | components |
| --- | --- | --- | --- | --- |
| @heroui/docs | apps/docs/src/app/[lang]/layout.tsx | apps/docs/src/app/[lang]/layout.tsx::Layout | apps/docs/src/app/[lang]/layout.tsx:35 | DesignThemeScript, CustomRootProvider, Analytics, PlausibleAnalytics |
| @heroui/docs | apps/docs/src/app/[lang]/(home)/layout.tsx | apps/docs/src/app/[lang]/(home)/layout.tsx::Layout | apps/docs/src/app/[lang]/(home)/layout.tsx:16 |  |
| @heroui/docs | apps/docs/src/app/[lang]/docs/layout.tsx | apps/docs/src/app/[lang]/docs/layout.tsx::Layout | apps/docs/src/app/[lang]/docs/layout.tsx:24 |  |
| @heroui/docs | apps/docs/src/app/docs/native-showcase/layout.tsx | apps/docs/src/app/docs/native-showcase/layout.tsx::NativeShowcaseLayout | apps/docs/src/app/docs/native-showcase/layout.tsx:12 |  |

### middleware

| module | what | symbol | at | matcher |
| --- | --- | --- | --- | --- |
| @heroui/docs | gone paths, the Markdown rewrite to /agent-markdown and the default-locale redirect of unprefixed paths | apps/docs/src/proxy.ts::proxy | apps/docs/src/proxy.ts:93 | apps/docs/src/proxy.ts:172 |
| @heroui/docs | /:lang/docs/:path*.mdx and /docs/:path*.mdx to /llms.mdx; the redirects of next-redirects.ts | apps/docs/next.config.ts::rewrites | apps/docs/next.config.ts:129 |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| @heroui/react | packages/react/scripts/build.mjs | packages/react/scripts/build.mjs:313 | node scripts/build.mjs [--tsc] |
| @heroui/react | packages/react/scripts/add-component.mjs | packages/react/scripts/add-component.mjs:128 | node scripts/add-component.mjs <name>: scaffolds a component |
| @heroui/react | packages/react/scripts/build-docs.mjs | packages/react/scripts/build-docs.mjs:18 | prepack: writes packages/react/docs from the docs content |
| @heroui/styles | packages/styles/scripts/build.mjs | packages/styles/scripts/build.mjs:42 | node scripts/build.mjs [--tsc] |
| @heroui/styles | packages/styles/scripts/measure-bundle-size.mjs | packages/styles/scripts/measure-bundle-size.mjs:124 | node scripts/measure-bundle-size.mjs |
| @heroui/docs | apps/docs/scripts/build-skills.mjs | apps/docs/scripts/build-skills.mjs:14 | predev and prebuild |
| @heroui/docs | apps/docs/scripts/build-theme-presets.mjs | apps/docs/scripts/build-theme-presets.mjs:493 | predev and prebuild |
| @heroui/docs | apps/docs/skills/install.sh | apps/docs/skills/install.sh:3 | served by GET /install and run on a developer's machine: curl -sSL https://heroui.com/install \| bash -s [skill] |
|  | skills/heroui-react/scripts | skills/heroui-react/scripts/get_component_docs.mjs:20 | seven node scripts a coding agent runs from the installed heroui-react skill |
|  | skills/heroui-native/scripts | skills/heroui-native/scripts/get_component_docs.mjs:13 | four node scripts of the heroui-native skill |
|  | skills/heroui-migration/scripts | skills/heroui-migration/scripts/get_migration_guide.mjs:16 | five node scripts of the heroui-migration skill |
|  | skills/heroui-theming/scripts | skills/heroui-theming/scripts/_styles_dir.mjs:60 | three node scripts of the heroui-theming skill that read a local @heroui/styles |

### event

| module | what | at |
| --- | --- | --- |
| heroui | a pull request to canary, v3*, beta-* or rc-* runs the QA workflow | .github/workflows/QA.yaml:4 |
| heroui | a pushed v* tag, or a manual dispatch with dry_run, runs the release workflow | .github/workflows/release.yml:4 |
| heroui | a repository_dispatch from Vercel on deployment success or promotion runs the MCP extraction trigger | .github/workflows/trigger-mcp-extraction.yml:4 |
| heroui | git commit runs lint-staged and commitlint; a merge or rebase that changed pnpm-lock.yaml runs pnpm install | .husky/pre-commit:1 |

### test

| module | runner | at | files | pattern | configured_in | note |
| --- | --- | --- | --- | --- | --- | --- |
| @heroui/react | vitest | packages/react/vitest.config.ts:58 | 117 | tests/**/*.{test,ssr.test}.{ts,tsx} | packages/react/vitest.config.ts | project react-jsdom: 82 *.test and 35 *.ssr.test files |
| @heroui/react | vitest | packages/react/vitest.config.ts:77 | 33 | tests/**/*.browser.test.{ts,tsx} | packages/react/vitest.config.ts | project react-browser: Playwright Chromium through @heroui/testing/configs/browser |
| @heroui/docs | vitest | apps/docs/vitest.config.ts:36 | 10 | tests/**/*.test.{ts,tsx} | apps/docs/vitest.config.ts |  |
| @heroui/docs | node | apps/docs/package.json:18 | 1 | test_skills_scripts.mjs | apps/docs/test_skills_scripts.mjs | runs the skill scripts against the dev, staging or production MCP API |

## 10. Routes and their callers

| module | method | path | from | caller | handler | note | address |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @heroui/docs | POST | /api/newsletter |  | apps/docs/src/components/newsletter-form.tsx:58 | apps/docs/src/app/api/newsletter/route.ts::POST |  |  |
| @heroui/docs | POST | /api/heroui-agent/auth-token |  | apps/docs/src/components/ai/heroui-docs-agent.tsx:26 | apps/docs/src/app/api/heroui-agent/auth-token/route.ts::POST |  |  |
| @heroui/docs | GET | /api/agent/page |  | apps/docs/src/components/ai/docs-agent-tools.ts:358 | apps/docs/src/app/api/agent/page/route.ts::GET |  |  |
| @heroui/docs | GET | /api/agent/search |  | apps/docs/src/components/ai/docs-agent-tools.ts:479 | apps/docs/src/app/api/agent/search/route.ts::GET |  |  |
| @heroui/docs | GET | /api/agent/page |  | apps/docs/src/components/ai/docs-agent-tools.ts:521 | apps/docs/src/app/api/agent/page/route.ts::GET |  |  |
| @heroui/docs | GET | /api/agent/search |  | apps/docs/src/components/ai/docs-agent-tools.ts:587 | apps/docs/src/app/api/agent/search/route.ts::GET |  |  |
| @heroui/docs | GET | /llms-raw.mdx/[...slug] |  | apps/docs/src/components/ai/page-actions.tsx:57 | apps/docs/src/app/llms-raw.mdx/[...slug]/route.ts::GET |  |  |
| @heroui/docs | GET | /api/search |  | apps/docs/src/components/search-dialog.tsx:218 | apps/docs/src/app/api/search/route.ts::GET | Fumadocs' default address of useDocsSearch with type fetch |  |
| @heroui/docs | GET | /agent-markdown |  | apps/docs/src/proxy.ts:126 | apps/docs/src/app/agent-markdown/route.ts::GET | internal rewrite of a request that accepts Markdown |  |
| @heroui/docs | GET | /llms.mdx/[...slug] |  | apps/docs/next.config.ts:132 | apps/docs/src/app/llms.mdx/[...slug]/route.ts::GET | rewrite of /:lang(en\|cn)/docs/:path*.mdx |  |
| @heroui/docs | GET | /llms.mdx/[...slug] |  | apps/docs/next.config.ts:136 | apps/docs/src/app/llms.mdx/[...slug]/route.ts::GET | rewrite of /docs/:path*.mdx |  |
| @heroui/docs | GET | /api/agent |  | apps/docs/src/app/llms.txt/route.ts:20 | apps/docs/src/app/api/agent/route.ts::GET | listed as a link through llms-utils.ts:84, not fetched |  |
| @heroui/docs | GET | /skills/[skill] |  | apps/docs/skills/install.sh:51 | apps/docs/src/app/skills/[skill]/route.ts::GET |  | BASE_URL (install.sh:20), filled by GET /install with the request's host |
| @heroui/docs | GET | /react/llms.txt |  | skills/heroui-react/scripts/list_components.mjs:48 | apps/docs/src/app/react/llms.txt/route.ts::GET |  | https://heroui.com (list_components.mjs:14) |
| @heroui/docs | GET | /native/llms.txt |  | skills/heroui-native/scripts/list_components.mjs:48 | apps/docs/src/app/native/llms.txt/route.ts::GET |  | https://heroui.com (list_components.mjs:14) |
| @heroui/docs | GET | /llms.mdx/[...slug] |  | skills/heroui-react/scripts/get_component_docs.mjs:105 | apps/docs/src/app/llms.mdx/[...slug]/route.ts::GET |  | https://heroui.com/docs/react/components/<name>.mdx, rewritten by next.config.ts:136 |
| @heroui/docs | GET | /llms.mdx/[...slug] |  | skills/heroui-native/scripts/get_component_docs.mjs:68 | apps/docs/src/app/llms.mdx/[...slug]/route.ts::GET |  | https://heroui.com/docs/native/components/<name>.mdx, rewritten by next.config.ts:136 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Loops | POST {LOOPS_API_ENDPOINT}/contacts/create with the e-mail and source | apps/docs/src/app/api/newsletter/route.ts:22 |
| Featurebase | POST {FEATUREBASE_API_ENDPOINT}/changelog/subscribers | apps/docs/src/app/api/changelog/route.ts:22 |
| HeroUI Agent | createAuthToken of @heroui/agent/server for an anonymous identity | apps/docs/src/app/api/heroui-agent/auth-token/route.ts:39 |
| HeroUI Agent | the HeroUIAgent client component runs the conversation | apps/docs/src/components/ai/heroui-docs-agent.tsx:89 |
| PostHog | capture of heroui_skill_installed, only when NEXT_PUBLIC_APP_ENV is production | apps/docs/src/libs/posthog.ts:26 |
| HeroUI Pro | GET {NEXT_PUBLIC_PRO_URL}/docs/api/pro-components | apps/docs/src/lib/pro-components.ts:57 |
| HeroUI Pro | GET {NEXT_PUBLIC_PRO_API_URL}/api/prices from the browser | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:47 |
| GitHub | GET https://api.github.com/repos/{repo} for the star count | apps/docs/src/components/github-link.tsx:175 |
| GitHub | GET /repos/{repo}/pulls/{n}/commits | apps/docs/src/components/pr-contributors.tsx:101 |
| GitHub | GET /repos/{repo}/pulls/{n} | apps/docs/src/components/pr-contributors.tsx:126 |
| Plausible | tracker init for heroui.com | apps/docs/src/components/plausible-analytics.tsx:41 |
| Vercel Analytics | Analytics component | apps/docs/src/app/[lang]/layout.tsx:78 |
| Google Fonts | Inter through next/font/google at build | apps/docs/src/app/[lang]/layout.tsx:25 |
| DigitalOcean Spaces | remote image pattern of the Next.js image optimizer | apps/docs/next.config.ts:103 |
| SWAPI | GET /api/people/?search= | apps/docs/src/demos/en/autocomplete/asynchronous-filtering.tsx:14 |
| SWAPI | GET /api/people/?search= with paging | apps/docs/src/demos/en/combo-box/asynchronous-loading.tsx:26 |
| PokeAPI | GET /api/v2/pokemon with paging | apps/docs/src/demos/en/select/asynchronous-loading.tsx:14 |
| HeroUI MCP API | component docs from HEROUI_API_BASE | skills/heroui-react/scripts/get_component_docs.mjs:85 |
| HeroUI MCP API | GET /v1/docs/{path} | skills/heroui-react/scripts/get_docs.mjs:68 |
| HeroUI MCP API | component source | skills/heroui-react/scripts/get_source.mjs:38 |
| GitHub | raw source from raw.githubusercontent.com on the v3 branch as a fallback | skills/heroui-react/scripts/get_source.mjs:68 |
| HeroUI MCP API | component styles | skills/heroui-react/scripts/get_styles.mjs:38 |
| GitHub | raw styles from raw.githubusercontent.com as a fallback | skills/heroui-react/scripts/get_styles.mjs:68 |
| HeroUI MCP API | theme variables | skills/heroui-react/scripts/get_theme.mjs:62 |
| HeroUI MCP API | component list | skills/heroui-react/scripts/list_components.mjs:24 |
| HeroUI MCP API | native component docs from HEROUI_NATIVE_API_BASE | skills/heroui-native/scripts/get_component_docs.mjs:48 |
| HeroUI MCP API | GET /v1/docs/{path} | skills/heroui-native/scripts/get_docs.mjs:37 |
| HeroUI MCP API | native theme | skills/heroui-native/scripts/get_theme.mjs:110 |
| HeroUI MCP API | native component list | skills/heroui-native/scripts/list_components.mjs:24 |
| HeroUI migration docs deployment | a migration guide as MDX | skills/heroui-migration/scripts/get_migration_guide.mjs:23 |
| pkg.pr.new | pkg-pr-new publish of packages/styles and packages/react | .github/workflows/QA.yaml:95 |
| GitHub | changelogithub creates the release from the previous tag | .github/workflows/release.yml:63 |
| npm | npm publish of the @heroui/styles tarball | .github/workflows/release.yml:75 |
| npm | npm publish of the @heroui/react tarball | .github/workflows/release.yml:84 |
| GitHub | repository_dispatch native-docs-deployed to heroui-inc/heroui-mcp | .github/workflows/trigger-mcp-extraction.yml:18 |
| GitHub | repository_dispatch react-docs-deployed to heroui-inc/heroui-mcp | .github/workflows/trigger-mcp-extraction.yml:37 |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| localStorage/heroui-docs-design-theme | browser localStorage key | apps/docs/src/utils/design-theme.ts:6 | entità | the chosen design theme id | apps/docs/src/utils/design-theme.ts:35 | apps/docs/src/utils/design-theme.ts:19, apps/docs/src/components/design-theme-script.tsx:16 |
| localStorage/heroui-docs-vibrant-palette | browser localStorage key | apps/docs/src/utils/design-theme.ts:8 | entità | whether the vibrant palette is on | apps/docs/src/utils/design-theme.ts:50 | apps/docs/src/hooks/use-design-theme.ts:64, apps/docs/src/components/ai/heroui-docs-agent.tsx:55, apps/docs/src/components/design-theme-script.tsx:21 |
| localStorage/theme-builder-custom-fonts | browser localStorage key | apps/docs/src/app/[lang]/themes/hooks/use-custom-fonts.ts:23 | entità | custom fonts added in the theme builder | apps/docs/src/app/[lang]/themes/hooks/use-custom-fonts.ts:65 | apps/docs/src/app/[lang]/themes/hooks/use-custom-fonts.ts:48 |
| localStorage/shuffle-warning-shown | browser localStorage key | apps/docs/src/app/[lang]/themes/constants.ts:269 | entità |  | apps/docs/src/app/[lang]/themes/components/shuffle-button.tsx:32 | apps/docs/src/app/[lang]/themes/components/shuffle-button.tsx:38 |
| localStorage/onboarding | browser localStorage key | apps/docs/src/app/[lang]/themes/components/onboarding.tsx:28 | entità |  | apps/docs/src/app/[lang]/themes/components/onboarding.tsx:32 | apps/docs/src/app/[lang]/themes/components/onboarding.tsx:28 |
| localStorage/github repository cache | browser localStorage keys, one per repository | apps/docs/src/components/github-link.tsx:25 | entità | the GitHub API answer with its time | apps/docs/src/components/github-link.tsx:58 | apps/docs/src/components/github-link.tsx:26 |
| localStorage/heroui-theme | browser localStorage key | packages/react/src/hooks/use-theme.ts:7 | entità | the theme name persisted by @heroui/react's useTheme hook | packages/react/src/hooks/use-theme.ts:104 | packages/react/src/hooks/use-theme.ts:71 |
| localStorage/react-scan-options | browser localStorage key | packages/storybook/.storybook/addons/react-scan/constants.ts:9 | entità | whether react-scan is enabled in Storybook | packages/storybook/.storybook/addons/react-scan/decorator.tsx:43 | packages/storybook/.storybook/addons/react-scan/decorator.tsx:26, packages/storybook/.storybook/addons/react-scan/decorator.tsx:40 |
| sessionStorage/heroui-pro-banner-dismissed-session | browser sessionStorage key | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:189 | entità |  | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:243 | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:198 |
| url/theme builder query | query parameters of /[lang]/themes kept by nuqs | apps/docs/src/app/[lang]/themes/hooks/use-variables-state.ts:15, apps/docs/src/app/[lang]/themes/hooks/use-preview-tab.tsx:8 | entità | the edited theme variables and the preview tab | apps/docs/src/app/[lang]/themes/hooks/use-variables-state.ts:15 | apps/docs/src/app/[lang]/themes/components/theme-code-panel.tsx:13 |
| fs/apps/docs/.source | generated modules of fumadocs-mdx, git-ignored | apps/docs/package.json:17, apps/docs/source.config.ts:6 | filesystem |  | apps/docs/package.json:17 | apps/docs/src/lib/source.ts:5 |
| fs/apps/docs/public/skills | generated tar.gz per skill, git-ignored | apps/docs/scripts/build-skills.mjs:15 | filesystem |  | apps/docs/scripts/build-skills.mjs:35 | apps/docs/src/app/skills/[skill]/route.ts:50, apps/docs/src/app/.well-known/agent-skills/index.json/route.ts:18 |
| fs/apps/docs/src/styles/theme-presets.css | committed generated CSS | apps/docs/scripts/build-theme-presets.mjs:13 | filesystem |  | apps/docs/scripts/build-theme-presets.mjs:493 | apps/docs/src/app/global.css:9 |
| fs/packages/react/docs | generated Markdown shipped in the package, git-ignored | packages/react/scripts/build-docs.mjs:20, packages/react/package.json:24 | filesystem |  | packages/react/scripts/build-docs.mjs:476, packages/react/scripts/build-docs.mjs:482 | .github/workflows/release.yml:83 |
| fs/packages/react/dist | build output, git-ignored | packages/react/scripts/build.mjs:13 | filesystem |  | packages/react/scripts/build.mjs:22, packages/react/scripts/build.mjs:32 | .github/workflows/release.yml:83, .github/workflows/QA.yaml:95 |
| fs/packages/styles/dist | build output, git-ignored | packages/styles/scripts/build.mjs:20 | filesystem |  | packages/styles/scripts/build.mjs:20, packages/styles/scripts/build.mjs:36 | .github/workflows/release.yml:74, .github/workflows/QA.yaml:95 |
| fs/packages/react/coverage | coverage reports, git-ignored | packages/react/vitest.config.ts:45 | filesystem |  | packages/react/vitest.config.ts:45 | .github/workflows/QA.yaml:69 |

## 13. Configuration

| declared_in | key | reads | default | secret |
| --- | --- | --- | --- | --- |
| apps/docs/env.ts:6, apps/docs/.env.example:1 | NEXT_PUBLIC_APP_ENV | apps/docs/next.config.ts:17, apps/docs/src/utils/env.ts:4, apps/docs/src/libs/posthog.ts:22 | development |  |
| apps/docs/env.ts:7, apps/docs/.env.example:2 | NEXT_PUBLIC_CDN_URL | apps/docs/src/utils/env.ts:26 |  |  |
| apps/docs/env.ts:8, apps/docs/.env.example:12 | NEXT_PUBLIC_HEROUI_AGENT_ID | apps/docs/src/lib/heroui-agent.ts:4 | the uuid of heroui-agent.ts:1 |  |
| apps/docs/env.ts:9, apps/docs/.env.example:10 | NEXT_PUBLIC_POSTHOG_HOST | apps/docs/src/libs/posthog.ts:13 |  |  |
| apps/docs/env.ts:10, apps/docs/.env.example:11 | NEXT_PUBLIC_POSTHOG_KEY | apps/docs/src/libs/posthog.ts:6, apps/docs/src/libs/posthog.ts:10 |  |  |
| apps/docs/env.ts:11, apps/docs/.env.example:7 | NEXT_PUBLIC_PRO_API_URL | apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:28 |  |  |
| apps/docs/env.ts:12, apps/docs/.env.example:8 | NEXT_PUBLIC_PRO_URL | apps/docs/src/lib/pro-components.ts:34, apps/docs/src/app/[lang]/(home)/components/pro-constants.ts:5, apps/docs/src/app/[lang]/themes/constants.ts:42 | https://heroui.pro |  |
| apps/docs/env.ts:13, apps/docs/.env.example:9 | NEXT_PUBLIC_SHOW_PRE_SALE_BANNER | apps/docs/src/app/[lang]/(home)/components/pro-constants.ts:3 | false |  |
| apps/docs/env.ts:40 | NODE_ENV | apps/docs/env.ts:32, apps/docs/src/components/native/qr-preview-popover/qr-preview-popover.tsx:76 | development |  |
| apps/docs/env.ts:38, apps/docs/.env.example:3, turbo.json:13 | LOOPS_API_ENDPOINT | apps/docs/src/app/api/newsletter/route.ts:14 | https://app.loops.so/api/v1 |  |
| apps/docs/env.ts:39, apps/docs/.env.example:4, turbo.json:14 | LOOPS_API_KEY | apps/docs/src/app/api/newsletter/route.ts:13 |  | yes |
| apps/docs/env.ts:35, apps/docs/.env.example:5, turbo.json:15 | FEATUREBASE_API_ENDPOINT | apps/docs/src/app/api/changelog/route.ts:14 | https://do.featurebase.app/v2 |  |
| apps/docs/env.ts:36, apps/docs/.env.example:6, turbo.json:16 | FEATUREBASE_API_KEY | apps/docs/src/app/api/changelog/route.ts:13 |  | yes |
| apps/docs/env.ts:37, apps/docs/.env.example:13 | HEROUI_AGENT_API_KEY | apps/docs/src/app/api/heroui-agent/auth-token/route.ts:23 |  | yes |
| turbo.json:11 | VERCEL_ENV |  |  |  |
| turbo.json:12 | STORYBOOK_READY_ONLY | packages/storybook/.storybook/main.ts:16 | false |  |
| turbo.json:50 | PLAYWRIGHT_BROWSERS_PATH |  |  |  |
| skills/heroui-react/scripts/get_component_docs.mjs:20 | HEROUI_API_BASE | skills/heroui-react/scripts/get_component_docs.mjs:20, skills/heroui-react/scripts/get_docs.mjs:22, skills/heroui-react/scripts/get_source.mjs:13, skills/heroui-react/scripts/get_styles.mjs:13, skills/heroui-react/scripts/get_theme.mjs:12, skills/heroui-react/scripts/list_components.mjs:12 | https://mcp-api.heroui.com |  |
| skills/heroui-native/scripts/get_component_docs.mjs:13 | HEROUI_NATIVE_API_BASE | skills/heroui-native/scripts/get_component_docs.mjs:13, skills/heroui-native/scripts/get_docs.mjs:15, skills/heroui-native/scripts/get_theme.mjs:12, skills/heroui-native/scripts/list_components.mjs:12 | https://native-mcp-api.heroui.com |  |
| skills/heroui-react/scripts/_local_docs.mjs:48 | HEROUI_DOCS_SOURCE | skills/heroui-react/scripts/_local_docs.mjs:48 |  |  |
| skills/heroui-migration/scripts/get_migration_guide.mjs:15 | HEROUI_MIGRATION_DOCS_BASE | skills/heroui-migration/scripts/get_migration_guide.mjs:15, skills/heroui-migration/scripts/get_component_migration_guides.mjs:14, skills/heroui-migration/scripts/get_hooks_migration_guide.mjs:13, skills/heroui-migration/scripts/get_styling_migration_guide.mjs:13 | https://heroui-git-docs-migration-heroui.vercel.app/docs/react/migration |  |
| skills/heroui-theming/scripts/_styles_dir.mjs:60 | HEROUI_STYLES_DIR | skills/heroui-theming/scripts/_styles_dir.mjs:60 |  |  |
| apps/docs/skills/install.sh:20 | BASE_URL | apps/docs/skills/install.sh:21 | the {{BASE_URL}} the /install route fills in |  |
| apps/docs/skills/install.sh:16 | HEROUI_SKILL_SCOPE | apps/docs/skills/install.sh:26 | global |  |
| apps/docs/skills/install.sh:24 | CODEX_HOME | apps/docs/skills/install.sh:24 | $HOME/.codex |  |
| .github/workflows/release.yml:65 | GITHUB_TOKEN | .github/workflows/release.yml:63 |  | yes |
| .github/workflows/trigger-mcp-extraction.yml:20, .github/workflows/trigger-mcp-extraction.yml:39 | MCP_DISPATCH_TOKEN | .github/workflows/trigger-mcp-extraction.yml:18, .github/workflows/trigger-mcp-extraction.yml:37 |  | yes |
| .github/workflows/trigger-mcp-extraction.yml:20, .github/workflows/trigger-mcp-extraction.yml:39 | MCP_DISPATCH_TOKEN | .github/workflows/trigger-mcp-extraction.yml:20, .github/workflows/trigger-mcp-extraction.yml:39 |  | yes |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | from_docs | also_in | targets | before | shell | runner | scope | configured_in | interactive | port | port_in | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | heroui |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/common-actions/install/action.yml:31 | run: pnpm install --frozen-lockfile | Installs all workspace dependencies from pnpm-lock.yaml; triggers root prepare (husky), root postinstall (typegen:docs), and @heroui/docs postinstall (fumadocs-mdx). | `{"tools": [{"name": "pnpm", "at": ".github/common-actions/install/action.yml:8"}, {"name": "node from .nvmrc", "at": ".github/common-actions/install/action.yml:16"}]}` | Every job of QA.yaml and release.yml runs it through the ./.github/common-actions/install composite action. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  |  | . | pnpm, i, --hoist | project | dichiarato | CONTRIBUTING.md:136 | pnpm i --hoist | Documented local dependency installation for the pnpm workspace. |  |  | not measured | yes | AGENTS.md:52 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  |  | . | pnpm, --filter, @heroui/testing, exec, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/QA.yaml:56 | run: pnpm --filter @heroui/testing exec playwright install --with-deps chromium | Installs Playwright Chromium and its OS dependencies for @heroui/react's react-browser Vitest project. |  |  | not measured |  | .github/workflows/release.yml:40 | @heroui/testing, @heroui/react | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}]` |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  |  | . | pnpm, --filter, @heroui/testing, exec, playwright, install, chromium | project | dichiarato | CONTRIBUTING.md:196 | pnpm --filter @heroui/testing exec playwright install chromium | Documented one-time local Playwright Chromium install before running browser suites or pnpm test. |  |  | not measured | yes | AGENTS.md:84 | @heroui/testing, @heroui/react |  |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  |  | . | husky | project | dichiarato | package.json:45 | "prepare": "husky" | Installs the Husky Git hooks; runs automatically on pnpm install. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  |  | . | pnpm, typegen:docs | project | dichiarato | package.json:46 | "postinstall": "pnpm typegen:docs" | Runs Next.js route type generation in @heroui/docs automatically after pnpm install. |  |  | not measured |  |  | @heroui/docs |  |  |  |  |  |  |  |  |  |  |
| prepares | heroui |  | package.json:46 | . | dotenv, --, pnpm, --filter, @heroui/docs, typegen | project | dichiarato | package.json:39 | "typegen:docs": "dotenv -- pnpm --filter @heroui/docs typegen" | Loads .env and runs next typegen in @heroui/docs. |  |  | not measured |  |  | @heroui/docs |  |  |  |  |  |  |  |  |  |  |
| prepares | @heroui/docs |  |  | apps/docs | node, scripts/build-skills.mjs, &&, node, scripts/build-theme-presets.mjs | project | dichiarato | apps/docs/package.json:7 | "predev": "node scripts/build-skills.mjs && node scripts/build-theme-presets.mjs" | Packs each agent skill into apps/docs/public/skills/*.tar.gz and regenerates apps/docs/src/styles/theme-presets.css before dev and build. |  |  | not measured |  | apps/docs/package.json:9 |  |  | yes |  |  |  |  |  |  |  |  |
| prepares | @heroui/docs |  |  | apps/docs | next, typegen | project | dichiarato | apps/docs/package.json:16 | "typegen": "next typegen" | Generates Next.js typed route definitions for @heroui/docs. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @heroui/docs |  |  | apps/docs | fumadocs-mdx | project | dichiarato | apps/docs/package.json:17 | "postinstall": "fumadocs-mdx" | Compiles apps/docs/content MDX files into the generated apps/docs/.source modules after install. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | heroui |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/QA.yaml:27 | run: pnpm build | Builds @heroui/styles and @heroui/react through Turborepo in CI. |  |  | not measured |  | .github/workflows/QA.yaml:92, .github/workflows/release.yml:46 | @heroui/styles, @heroui/react | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}]` |  |  |  |  |  |  |  |  |  |
| builds | heroui |  |  | . | turbo, build, --filter=@heroui/styles, --filter=@heroui/react | project | dichiarato | package.json:18 | "build": "turbo build --filter=@heroui/styles --filter=@heroui/react" | Builds the published @heroui/styles and @heroui/react library packages. |  |  | not measured |  |  | @heroui/styles, @heroui/react |  |  |  |  |  |  |  |  |  |  |
| builds | heroui | Documentation site |  | . | dotenv, --, turbo, build, --filter=@heroui/docs | project | dichiarato | package.json:19 | "build:docs": "dotenv -- turbo build --filter=@heroui/docs" | Loads .env and builds the @heroui/docs Next.js site through Turborepo (apps/docs/turbo.json overrides build.dependsOn to [] because docs imports @heroui/react and @heroui/styles from source). | `{"env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` |  | not measured |  |  | @heroui/docs |  |  |  |  |  |  |  |  |  |  |
| builds | heroui |  |  | . | turbo, build, --filter=@heroui/react | project | dichiarato | package.json:20 | "build:react": "turbo build --filter=@heroui/react" | Builds @heroui/react and its dependency @heroui/styles through Turborepo. |  |  | not measured |  |  | @heroui/react |  |  |  |  |  |  |  |  |  |  |
| builds | heroui | Storybook |  | . | dotenv, --, turbo, build, --filter=@heroui/storybook | project | dichiarato | package.json:21 | "build:storybook": "dotenv -- turbo build --filter=@heroui/storybook" | Loads .env and builds the static Storybook site through Turborepo. |  |  | not measured |  |  | @heroui/storybook |  |  |  |  |  |  |  |  |  |  |
| builds | heroui | Storybook |  | . | dotenv, --, pnpm, build:storybook | project | dichiarato | package.json:22 | "build:sb": "dotenv -- pnpm build:storybook" | Shorthand alias for build:storybook. |  |  | not measured |  |  | @heroui/storybook |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/react |  |  | packages/react | node, scripts/build.mjs, --tsc | project | dichiarato | packages/react/package.json:49 | "build": "node scripts/build.mjs --tsc" | Bundles @heroui/react with Rollup, adds use-client directives, copies styles.css, emits TypeScript declarations, and writes bundle sizes. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/react |  |  | packages/react | node, scripts/build.mjs | project | dichiarato | packages/react/package.json:50 | "build:fast": "node scripts/build.mjs" | Bundles @heroui/react with Rollup without emitting TypeScript declarations. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/react |  |  | packages/react | rollup, -c, rollup.config.mjs, --watch | project | dichiarato | packages/react/package.json:48 | "dev": "rollup -c rollup.config.mjs --watch" | Rebuilds @heroui/react on file changes in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/react |  |  | packages/react | node, scripts/build-docs.mjs | project | dichiarato | packages/react/package.json:51 | "build:agent-docs": "node scripts/build-docs.mjs" | Generates packages/react/docs Markdown documentation for coding agents from apps/docs MDX and demos. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/styles |  |  | packages/styles | node, scripts/build.mjs, --tsc | project | dichiarato | packages/styles/package.json:51 | "build": "node scripts/build.mjs --tsc" | Bundles @heroui/styles recipes with Rollup, emits declarations, copies CSS layers into dist, and builds minified dist/heroui.min.css. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/styles |  |  | packages/styles | rollup, -c, rollup.config.mjs, --watch | project | dichiarato | packages/styles/package.json:52 | "dev": "rollup -c rollup.config.mjs --watch" | Rebuilds @heroui/styles variant recipes on file changes in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/storybook | Storybook |  | packages/storybook | storybook, build | project | dichiarato | packages/storybook/package.json:8 | "build": "storybook build" | Builds the static Storybook output into storybook-static. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @heroui/docs | Documentation site |  | apps/docs | next, build | project | dichiarato | apps/docs/package.json:10 | "build": "next build" | Builds the Next.js documentation site into .next; run via pnpm build so prebuild packs skill tarballs and updates theme-presets.css. | `{"commands": [{"name": "fumadocs-mdx (apps/docs postinstall)", "at": "apps/docs/package.json:17"}], "env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` | apps/docs/next.config.ts:145 sets typescript.ignoreBuildErrors: true. | not measured |  |  |  | `[{"root": "apps/docs", "argv": ["node", "scripts/build-skills.mjs", "&&", "node", "scripts/build-theme-presets.mjs"], "declared_in": "apps/docs/package.json:9"}]` |  |  |  |  |  |  |  |  |  |
| tests | heroui |  |  | . | pnpm, test:browser | ci | dichiarato | .github/workflows/QA.yaml:59 | run: pnpm test:browser | Runs @heroui/react's Playwright Chromium component tests in the PR QA workflow. |  |  | not measured |  |  | @heroui/react | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}, {"root": ".", "argv": ["pnpm", "--filter", "@heroui/testing", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/QA.yaml:56"}]` |  | vitest | ui |  |  |  |  |  |  |
| tests | heroui |  |  | . | pnpm, test:coverage | ci | dichiarato | .github/workflows/QA.yaml:62 | run: pnpm test:coverage | Runs @heroui/react's jsdom test suites with v8 coverage thresholds in the PR QA workflow. |  |  | not measured |  |  | @heroui/react | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}]` |  | vitest | unit |  |  |  |  |  |  |
| tests | heroui |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/release.yml:43 | run: pnpm test | Runs every workspace member's test script (@heroui/react jsdom + Playwright browser suites and @heroui/docs Vitest suites) in the release workflow. |  |  | not measured |  |  | @heroui/react, @heroui/docs | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}, {"root": ".", "argv": ["pnpm", "--filter", "@heroui/testing", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/release.yml:40"}]` |  | vitest | unit |  |  |  |  |  |  |
| tests | heroui |  |  | . | turbo, test | project | dichiarato | package.json:36 | "test": "turbo test" | Runs the test script of @heroui/react (jsdom + Playwright Chromium) and @heroui/docs through Turborepo after building dependencies. | `{"commands": [{"name": "pnpm --filter @heroui/testing exec playwright install chromium", "at": "CONTRIBUTING.md:196"}]}` |  | not measured |  |  | @heroui/react, @heroui/docs |  |  | vitest | unit |  |  |  |  |  |  |
| tests | heroui |  |  | . | turbo, test:browser, --filter=@heroui/react | project | dichiarato | package.json:37 | "test:browser": "turbo test:browser --filter=@heroui/react" | Runs @heroui/react's Playwright Chromium component tests through Turborepo. | `{"commands": [{"name": "pnpm --filter @heroui/testing exec playwright install chromium", "at": "CONTRIBUTING.md:196"}]}` |  | not measured |  |  | @heroui/react |  |  | vitest | ui |  |  |  |  |  |  |
| tests | heroui |  |  | . | turbo, test:coverage, --filter=@heroui/react | project | dichiarato | package.json:38 | "test:coverage": "turbo test:coverage --filter=@heroui/react" | Runs @heroui/react's jsdom test suites with v8 coverage through Turborepo. |  |  | not measured |  |  | @heroui/react |  |  | vitest | unit |  |  |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest, run | project | dichiarato | packages/react/package.json:55 | "test": "vitest run" | Runs both Vitest projects of @heroui/react: react-jsdom (117 unit/SSR files) and react-browser (33 Playwright Chromium files). | `{"commands": [{"name": "pnpm --filter @heroui/testing exec playwright install chromium", "at": "CONTRIBUTING.md:196"}]}` |  | not measured |  |  |  |  |  | vitest | unit | packages/react/vitest.config.ts:14 |  |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest | project | dichiarato | packages/react/package.json:56 | "test:watch": "vitest" | Runs @heroui/react Vitest suites in interactive watch mode. |  |  | not measured |  |  |  |  |  | vitest | unit | packages/react/vitest.config.ts:14 | yes |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest, run, --project, react-jsdom | project | dichiarato | packages/react/package.json:57 | "test:jsdom": "vitest run --project react-jsdom" | Runs the 117 jsdom and SSR component test files of @heroui/react without a real browser. |  |  | not measured |  |  |  |  |  | vitest | unit | packages/react/vitest.config.ts:58 |  |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest, run, --project, react-browser | project | dichiarato | packages/react/package.json:58 | "test:browser": "vitest run --project react-browser" | Runs the 33 Playwright Chromium browser component tests of @heroui/react against the real compiled Tailwind stylesheet. | `{"commands": [{"name": "pnpm --filter @heroui/testing exec playwright install chromium", "at": "CONTRIBUTING.md:196"}]}` |  | not measured |  |  |  |  |  | vitest | ui | packages/react/vitest.config.ts:77 |  |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest, run, --coverage, --project, react-jsdom | project | dichiarato | packages/react/package.json:59 | "test:coverage": "vitest run --coverage --project react-jsdom" | Runs the react-jsdom tests with v8 coverage and enforces the CI threshold ratchet. |  |  | not measured |  |  |  |  |  | vitest | unit | packages/react/vitest.config.ts:22 |  |  |  |  |  |
| tests | @heroui/react |  |  | packages/react | vitest, related, --changed, --project, react-jsdom | project | dichiarato | packages/react/package.json:60 | "test:changed": "vitest related --changed --project react-jsdom" | Runs react-jsdom tests related to files changed in git. |  |  | not measured |  |  |  |  |  | vitest | unit | packages/react/vitest.config.ts:58 |  |  |  |  |  |
| tests | @heroui/docs |  |  | apps/docs | vitest, run | project | dichiarato | apps/docs/package.json:12 | "test": "vitest run" | Runs the 10 Vitest suites in apps/docs/tests in the node environment (vitest.config.ts supplies NEXT_PUBLIC_CDN_URL, NEXT_PUBLIC_APP_ENV, and NODE_ENV). | `{"commands": [{"name": "fumadocs-mdx (generates apps/docs/.source imported via @/.source)", "at": "apps/docs/vitest.config.ts:13"}]}` | apps/docs/src/components/ai/docs-agent-tools.browser.test.ts is outside the tests/**/*.test.{ts,tsx} include glob and is not run. | not measured |  |  |  |  |  | vitest | unit | apps/docs/vitest.config.ts:5 |  |  |  |  |  |
| tests | @heroui/docs |  |  | apps/docs | node, test_skills_scripts.mjs | project | dichiarato | apps/docs/package.json:18 | "test:skills": "node test_skills_scripts.mjs" | Exercises the heroui-react skill scripts against the production HeroUI MCP API (https://mcp-api.heroui.com). |  |  | not measured |  |  |  |  |  | node | integration |  |  |  |  |  |  |
| tests | @heroui/docs |  |  | apps/docs | node, test_skills_scripts.mjs, --env, dev | project | dichiarato | apps/docs/package.json:19 | "test:skills:dev": "node test_skills_scripts.mjs --env dev" | Exercises the heroui-react skill scripts against a local HeroUI MCP API server on port 8787. | `{"services": [{"name": "local HeroUI MCP API on http://localhost:8787", "at": "apps/docs/test_skills_scripts.mjs:39"}]}` |  | not measured |  |  |  |  |  | node | integration |  |  |  |  |  |  |
| tests | @heroui/docs |  |  | apps/docs | node, test_skills_scripts.mjs, --env, staging | project | dichiarato | apps/docs/package.json:20 | "test:skills:staging": "node test_skills_scripts.mjs --env staging" | Exercises the heroui-react skill scripts against https://staging-mcp-api.heroui.com. |  |  | not measured |  |  |  |  |  | node | integration |  |  |  |  |  |  |
| tests | @heroui/docs |  |  | apps/docs | node, test_skills_scripts.mjs, --env, production | project | dichiarato | apps/docs/package.json:21 | "test:skills:prod": "node test_skills_scripts.mjs --env production" | Exercises the heroui-react skill scripts against https://mcp-api.heroui.com. |  |  | not measured |  |  |  |  |  | node | integration |  |  |  |  |  |  |
| starts |  | Storybook |  | . | dotenv, --, turbo, dev, --filter=@heroui/storybook | project | dichiarato | package.json:16 | "dev": "dotenv -- turbo dev --filter=@heroui/storybook" | Loads .env and starts Storybook in development mode through Turborepo on port 6006. |  |  | not measured |  |  | @heroui/storybook |  |  |  |  |  |  | 6006 | packages/storybook/package.json:7 | web | yes |
| starts |  | Documentation site |  | . | dotenv, --, turbo, dev, --filter=@heroui/docs | project | dichiarato | package.json:17 | "dev:docs": "dotenv -- turbo dev --filter=@heroui/docs" | Loads .env and starts the Next.js documentation site in development mode through Turborepo on port 3000. | `{"env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` |  | not measured |  |  | @heroui/docs |  |  |  |  |  |  | 3000 | apps/docs/src/utils/env.ts:10 | web | yes |
| starts |  | Documentation site |  | . | dotenv, --, turbo, start, --filter=@heroui/docs | project | dichiarato | package.json:23 | "start:docs": "dotenv -- turbo start --filter=@heroui/docs" | Loads .env and serves the built Next.js documentation site through Turborepo on port 3000. | `{"commands": [{"name": "pnpm build:docs", "at": "package.json:19"}], "env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` |  | not measured |  |  | @heroui/docs |  |  |  |  |  |  | 3000 | apps/docs/src/utils/env.ts:10 | web | yes |
| starts |  | Storybook |  | . | dotenv, --, turbo, start, --filter=@heroui/storybook | project | dichiarato | package.json:24 | "start:storybook": "dotenv -- turbo start --filter=@heroui/storybook" | Forwards to @heroui/storybook's start script through Turborepo. |  | Broken at this commit: @heroui/storybook's start script runs storybook start, which Storybook 10 CLI does not provide. | not measured |  |  | @heroui/storybook |  |  |  |  |  |  |  |  | web | yes |
| starts | @heroui/storybook | Storybook |  | packages/storybook | storybook, dev, --host, 127.0.0.1, --port, 6006, --no-open | project | dichiarato | packages/storybook/package.json:7 | "dev": "storybook dev --host 127.0.0.1 --port 6006 --no-open" | Starts Storybook with Vite on http://127.0.0.1:6006 for the component stories. |  |  | not measured |  |  |  |  |  |  |  |  |  | 6006 | packages/storybook/package.json:7 | web |  |
| starts | @heroui/storybook | Storybook |  | packages/storybook | storybook, start | project | dichiarato | packages/storybook/package.json:9 | "start": "storybook start" | Declared start script for Storybook. |  | Broken at this commit: Storybook 10 CLI has no start subcommand; use storybook dev or serve storybook-static after storybook build. | not measured |  |  |  |  |  |  |  |  |  |  |  | web |  |
| starts | @heroui/docs | Documentation site |  | apps/docs | next, dev | project | dichiarato | apps/docs/package.json:8 | "dev": "next dev" | Starts the Next.js documentation site in development mode; run via pnpm dev so predev packs skill tarballs and builds theme-presets.css. | `{"commands": [{"name": "fumadocs-mdx (apps/docs postinstall)", "at": "apps/docs/package.json:17"}], "env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` |  | not measured |  |  |  | `[{"root": "apps/docs", "argv": ["node", "scripts/build-skills.mjs", "&&", "node", "scripts/build-theme-presets.mjs"], "declared_in": "apps/docs/package.json:7"}]` |  |  |  |  |  | 3000 | apps/docs/src/utils/env.ts:10 | web |  |
| starts | @heroui/docs | Documentation site |  | apps/docs | next, start | project | dichiarato | apps/docs/package.json:11 | "start": "next start" | Serves the built Next.js documentation site on port 3000. | `{"commands": [{"name": "next build in apps/docs", "at": "apps/docs/package.json:10"}], "env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | 3000 | apps/docs/src/utils/env.ts:10 | web |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | ports | surface | rests_on | before | needs | in_daodan | env | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  | . | dotenv, --, turbo, dev, --filter=@heroui/storybook, --filter=@heroui/docs | proposal | proposto | Installs dependencies, builds @heroui/styles and @heroui/react, and starts both Storybook (6006) and the documentation site (3000) together. | No script starts both Storybook and the documentation site together; Turborepo's persistent dev task accepts multiple --filter flags to run both web interfaces concurrently after installing dependencies and building the library packages. | yes | `[{"service": "@heroui/storybook", "port": 6006, "port_in": "packages/storybook/package.json:7"}, {"service": "@heroui/docs", "port": 3000, "port_in": "apps/docs/src/utils/env.ts:10"}]` | web | package.json:16, package.json:17, package.json:18, turbo.json:19, CONTRIBUTING.md:149, CONTRIBUTING.md:164 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/common-actions/install/action.yml:31"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/QA.yaml:27"}]` | `{"env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` | not measured |  |  |  |
| debug | @heroui/docs | Documentation site | apps/docs | next, dev | proposal | proposto | Starts the Next.js documentation site with the Node.js inspector enabled. | Next.js documents server-side debugging by running next dev with NODE_OPTIONS=--inspect; the start script is next dev. |  |  | web | apps/docs/package.json:8 | `[{"root": "apps/docs", "argv": ["node", "scripts/build-skills.mjs", "&&", "node", "scripts/build-theme-presets.mjs"], "declared_in": "apps/docs/package.json:7"}]` | `{"commands": [{"name": "fumadocs-mdx (apps/docs postinstall)", "at": "apps/docs/package.json:17"}], "env": [{"name": "NEXT_PUBLIC_CDN_URL", "at": "apps/docs/env.ts:7"}]}` | not measured | `{"NODE_OPTIONS": "--inspect"}` | 3000 | apps/docs/src/utils/env.ts:10 |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NEXT_PUBLIC_CDN_URL | Base CDN URL validated as a required URL by apps/docs/env.ts for starting and building the docs site (apps/docs/vitest.config.ts:32 supplies http://localhost:3000 for Vitest only). | no | @heroui/docs | starts, builds, tests, debug | apps/docs/env.ts:7, apps/docs/env.ts:25, apps/docs/src/utils/env.ts:26 | yes |  | `[{"where": "template", "at": "apps/docs/.env.example:2", "how": "empty"}, {"where": "script", "at": "apps/docs/vitest.config.ts:32", "how": "literal"}]` |  |
| NEXT_PUBLIC_APP_ENV | Deployment environment (production, preview, or development); controls canonical base URL, indexing headers, and PostHog capture. | no | @heroui/docs | starts, builds, tests | apps/docs/env.ts:6, apps/docs/next.config.ts:17, apps/docs/src/utils/env.ts:4, apps/docs/src/libs/posthog.ts:22 | no | apps/docs/env.ts:6 | `[{"where": "template", "at": "apps/docs/.env.example:1", "how": "empty"}, {"where": "script", "at": "apps/docs/vitest.config.ts:31", "how": "literal"}]` |  |
| NEXT_PUBLIC_HEROUI_AGENT_ID | UUID of the HeroUI Docs Agent; falls back to DEFAULT_HEROUI_DOCS_AGENT_ID. | no | @heroui/docs | starts, builds | apps/docs/env.ts:8, apps/docs/src/lib/heroui-agent.ts:4 | no | apps/docs/src/lib/heroui-agent.ts:1 | `[{"where": "template", "at": "apps/docs/.env.example:12", "how": "empty"}]` |  |
| NEXT_PUBLIC_POSTHOG_HOST | PostHog ingest host used for server-side skill installation tracking in production. | no | @heroui/docs | starts, builds | apps/docs/env.ts:9, apps/docs/src/libs/posthog.ts:13 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:10", "how": "empty"}]` | PostHog skill-installation analytics |
| NEXT_PUBLIC_POSTHOG_KEY | Public PostHog project key; without it skill-installation event tracking is disabled. | no | @heroui/docs | starts, builds | apps/docs/env.ts:10, apps/docs/src/libs/posthog.ts:6 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:11", "how": "empty"}]` | PostHog skill-installation analytics |
| NEXT_PUBLIC_PRO_API_URL | HeroUI Pro API base URL fetched from the browser to show banner discount pricing. | no | @heroui/docs | starts, builds | apps/docs/env.ts:11, apps/docs/src/app/[lang]/(home)/components/pro-banner.tsx:28 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:7", "how": "empty"}]` | HeroUI Pro banner discount prices |
| NEXT_PUBLIC_PRO_URL | Base URL of HeroUI Pro for catalog fetches and links; defaults to https://heroui.pro. | no | @heroui/docs | starts, builds | apps/docs/env.ts:12, apps/docs/src/lib/pro-components.ts:34, apps/docs/src/app/[lang]/(home)/components/pro-constants.ts:5, apps/docs/src/app/[lang]/themes/constants.ts:42 | no | apps/docs/src/lib/pro-components.ts:34 | `[{"where": "template", "at": "apps/docs/.env.example:8", "how": "empty"}]` |  |
| NEXT_PUBLIC_SHOW_PRE_SALE_BANNER | Shows the HeroUI Pro pre-sale banner when set to true; defaults to false. | no | @heroui/docs | starts, builds | apps/docs/env.ts:13, apps/docs/src/app/[lang]/(home)/components/pro-constants.ts:3 | no | apps/docs/env.ts:15 | `[{"where": "template", "at": "apps/docs/.env.example:9", "how": "literal"}]` |  |
| NODE_ENV | Node environment (development or production); toggles dev-only warnings in @heroui/react, Storybook helpers, and the docs QR popover. | no | @heroui/docs, @heroui/react, @heroui/storybook | starts, builds, tests | apps/docs/env.ts:32, apps/docs/src/components/native/qr-preview-popover/qr-preview-popover.tsx:76, packages/react/src/components/color-slider/color-slider.tsx:70, packages/react/src/utils/collection-prop-injection.tsx:14, packages/react/src/utils/dom.tsx:43, packages/storybook/.storybook/utils/css-variable-reader.ts:52 | no | apps/docs/env.ts:40 | `[{"where": "script", "at": "apps/docs/vitest.config.ts:33", "how": "literal"}]` |  |
| LOOPS_API_ENDPOINT | Loops API base URL for POST /api/newsletter; defaults to https://app.loops.so/api/v1. | no | @heroui/docs | starts, builds | apps/docs/env.ts:38, apps/docs/src/app/api/newsletter/route.ts:14, turbo.json:13 | no | apps/docs/src/app/api/newsletter/route.ts:14 | `[{"where": "template", "at": "apps/docs/.env.example:3", "how": "empty"}]` |  |
| LOOPS_API_KEY | Loops bearer API key used by POST /api/newsletter; without it the route responds 500. | yes | @heroui/docs | starts, builds | apps/docs/env.ts:39, apps/docs/src/app/api/newsletter/route.ts:13, turbo.json:14 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:4", "how": "empty"}]` | newsletter subscription via Loops |
| FEATUREBASE_API_ENDPOINT | Featurebase API base URL for POST /api/changelog; defaults to https://do.featurebase.app/v2. | no | @heroui/docs | starts, builds | apps/docs/env.ts:35, apps/docs/src/app/api/changelog/route.ts:14, turbo.json:15 | no | apps/docs/src/app/api/changelog/route.ts:14 | `[{"where": "template", "at": "apps/docs/.env.example:5", "how": "empty"}]` |  |
| FEATUREBASE_API_KEY | Featurebase API key sent as X-API-Key by POST /api/changelog; without it the route responds 500. | yes | @heroui/docs | starts, builds | apps/docs/env.ts:36, apps/docs/src/app/api/changelog/route.ts:13, turbo.json:16 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:6", "how": "empty"}]` | changelog subscription via Featurebase |
| HEROUI_AGENT_API_KEY | Server-side HeroUI Agent API key used by POST /api/heroui-agent/auth-token; without it the route responds 503. | yes | @heroui/docs | starts, builds | apps/docs/env.ts:37, apps/docs/src/app/api/heroui-agent/auth-token/route.ts:23 | no |  | `[{"where": "template", "at": "apps/docs/.env.example:13", "how": "empty"}]` | HeroUI Docs Agent AI sidebar |
| VERCEL_ENV | Listed in Turborepo globalEnv to isolate build caches across Vercel deployment environments. | no | heroui | builds | turbo.json:11 | no |  |  |  |
| STORYBOOK_READY_ONLY | When set to true, restricts Storybook to stories whose title starts with Components. | no | @heroui/storybook, heroui | starts, builds | packages/storybook/.storybook/main.ts:16, turbo.json:12 | no | packages/storybook/.storybook/main.ts:16 |  |  |
| PLAYWRIGHT_BROWSERS_PATH | Passed through by Turborepo test and test:browser tasks to locate custom Playwright browser binaries. | no | heroui, @heroui/react | tests | turbo.json:50, turbo.json:56 | no |  |  |  |
| HEROUI_API_BASE | Base URL of the HeroUI React MCP API for the heroui-react skill scripts; defaults to https://mcp-api.heroui.com. | no | @heroui/docs | tests | skills/heroui-react/scripts/get_component_docs.mjs:20, skills/heroui-react/scripts/get_docs.mjs:22, skills/heroui-react/scripts/get_source.mjs:13, skills/heroui-react/scripts/get_styles.mjs:13, skills/heroui-react/scripts/get_theme.mjs:12, skills/heroui-react/scripts/list_components.mjs:12 | no | skills/heroui-react/scripts/get_component_docs.mjs:20 | `[{"where": "script", "at": "apps/docs/test_skills_scripts.mjs:117", "how": "variable"}]` |  |
| HEROUI_NATIVE_API_BASE | Base URL of the HeroUI Native MCP API for the heroui-native skill scripts; defaults to https://native-mcp-api.heroui.com. | no |  | starts | skills/heroui-native/scripts/get_component_docs.mjs:13, skills/heroui-native/scripts/get_docs.mjs:15, skills/heroui-native/scripts/get_theme.mjs:12, skills/heroui-native/scripts/list_components.mjs:12 | no | skills/heroui-native/scripts/get_component_docs.mjs:13 |  |  |
| HEROUI_DOCS_SOURCE | Set to remote to bypass local node_modules/@heroui/react/docs lookups in the heroui-react skill scripts. | no |  | starts | skills/heroui-react/scripts/_local_docs.mjs:48 | no |  |  |  |
| HEROUI_MIGRATION_DOCS_BASE | Base URL of the migration MDX deployment read by the heroui-migration skill scripts. | no |  | starts | skills/heroui-migration/scripts/get_migration_guide.mjs:15, skills/heroui-migration/scripts/get_component_migration_guides.mjs:14, skills/heroui-migration/scripts/get_hooks_migration_guide.mjs:13, skills/heroui-migration/scripts/get_styling_migration_guide.mjs:13 | no | skills/heroui-migration/scripts/get_migration_guide.mjs:15 |  |  |
| HEROUI_STYLES_DIR | Explicit path to a local @heroui/styles directory for the heroui-theming skill scripts. | no |  | starts | skills/heroui-theming/scripts/_styles_dir.mjs:60 | no |  |  |  |
| BASE_URL | Base URL used by install.sh to download skill tarballs; GET /install fills in the default host placeholder. | no | @heroui/docs | prepares | apps/docs/skills/install.sh:20 | no | apps/docs/skills/install.sh:20 |  |  |
| HEROUI_SKILL_SCOPE | Install scope (global or project) for install.sh when unpacking agent skills; defaults to global. | no | @heroui/docs | prepares | apps/docs/skills/install.sh:16 | no | apps/docs/skills/install.sh:16 |  |  |
| CODEX_HOME | Codex CLI configuration home directory used by install.sh; defaults to $HOME/.codex. | no | @heroui/docs | prepares | apps/docs/skills/install.sh:24 | no | apps/docs/skills/install.sh:24 |  |  |
| GITHUB_TOKEN | GitHub Actions token passed to changelogithub to create the GitHub Release during release.yml. | yes | heroui | release | .github/workflows/release.yml:65 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:65", "how": "secret"}]` |  |
| MCP_DISPATCH_TOKEN | GitHub token used by trigger-mcp-extraction.yml to dispatch docs-deployed events to heroui-inc/heroui-mcp. | yes | heroui | release | .github/workflows/trigger-mcp-extraction.yml:20, .github/workflows/trigger-mcp-extraction.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/trigger-mcp-extraction.yml:20", "how": "secret"}, {"where": "ci", "at": ".github/workflows/trigger-mcp-extraction.yml:39", "how": "secret"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| prompts/, .claude/, the skill SKILL.md files and skills/heroui-theming/references, and the README, CHANGELOG, CONTRIBUTING, CODE_OF_CONDUCT, AGENTS and CLAUDE files | documentation and agent instructions, owned only by the root node |
| .vscode/, .editorconfig, .npmrc, .nvmrc, .prettierignore, LICENSE, .github/ISSUE_TEMPLATE, .github/FUNDING.yml, .github/CODEOWNERS, patches/ | editor settings, repository metadata and a dependency patch with no runtime role; the patch applies to @rollup/plugin-node-resolve at install |
| where a page places the Newsletter form | mdx-components.tsx:176 offers NewsletterForm to MDX, but no file of apps/docs/content uses it at this commit |
| a caller of POST /api/changelog | the only call, in newsletter-form.tsx:77, is commented out; the route is reachable only by a direct request |
| how Vercel builds and deploys the site and whether Storybook is deployed | the Vercel project settings (build command, environment) are outside the repository; vercel.json sets only autoJobCancelation, and STORYBOOK_READY_ONLY in turbo.json hints at a hosted Storybook that no file names |
| the routing of heroui.com by the Website app | only a comment of next.config.ts:34 and the asset prefix describe it; the app lives in another repository |
| the path the search dialog calls | useDocsSearch with type fetch uses Fumadocs' default /api/search; no line of the project writes it |
| the 538 files of apps/docs/content and the about 1,570 demo files of apps/docs/src/demos | kept as two nodes; one node per page or per demo would be one node per file |
| apps/docs/src/components/ai/docs-agent-tools.browser.test.ts | no Vitest configuration includes it (apps/docs/vitest.config.ts includes tests/** only), so no command runs it |

### Of the graph

| what | class |
| --- | --- |
| the routes of apps/docs are files: no line writes the path of a page or route handler, it comes from the place of the file under src/app; each route's at is its exported handler with a literal | file_based_routing |
| the skill scripts and install.sh call a deployed site (https://heroui.com, BASE_URL); their routes are joined to the apps/docs code by path, but which commit is deployed is not in the repository | deployed_counterpart |
| the search dialog's call to /api/search is the default of Fumadocs' useDocsSearch; no line writes the path | framework_default_address |
| the calls of the @heroui/agent SDK (token issuance and conversation) happen inside the package; their hosts and paths are not in the repository | sdk_hidden_calls |
| POST /api/changelog has no caller (newsletter-form.tsx:77 is commented out) and NewsletterForm is offered to MDX by mdx-components.tsx:176 but no content page uses it | dead_code |
| about 85 component folders of packages/react/src/components with 69 stories, 165 test files, 538 content files and about 1,570 demo files are not enumerated as entry points: they are imported by the package entry, Storybook, the previews and the tests, not started | not_enumerated |
| apps/docs/.source (fumadocs-mdx), apps/docs/public/skills, packages/react/docs, the dist folders and packages/react/tsconfig.build.json exist only after a script runs; all are git-ignored or deleted again | generated_not_in_checkout |
| apps/docs/src/components/ai/docs-agent-tools.browser.test.ts is included by no Vitest configuration | unmatched_test |
| the start script of @heroui/storybook runs storybook start, a command the Storybook CLI does not list; root start:storybook forwards to it | broken_at_commit |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Storybook and Documentation site have no user login | All documentation pages, search, public agent APIs, and Storybook are unauthenticated (apps/docs/src/app/.well-known/oauth-authorization-server/route.ts:14); the docs agent issues anonymous tokens. | no_login |
| @heroui/docs | HeroUI Docs Agent sidebar, newsletter route, changelog route, and PostHog analytics | Each optional integration requires a real third-party API key (HEROUI_AGENT_API_KEY, LOOPS_API_KEY, FEATUREBASE_API_KEY, NEXT_PUBLIC_POSTHOG_KEY); core docs browsing, search, theme builder, and public agent APIs work without them. | external_account_required |
| @heroui/styles | no test suite | No test files or test script in packages/styles. | no_tests |
| @heroui/storybook | Storybook | No debug configuration (.vscode has no launch.json); stories run in the browser. | no_debug |
| @heroui/storybook | storybook start (packages/storybook/package.json:9) and root start:storybook (package.json:24) | The start script names no port (and invokes a subcommand Storybook 10 does not implement). | port_not_declared |
| heroui | lint, lint:fix, lint:docs, lint:react, lint:storybook (package.json:25-29; CI QA.yaml:40, release.yml:34), format, format:fix (package.json:30-31), typecheck, typecheck:docs, typecheck:react, typecheck:storybook (package.json:32-35; CI QA.yaml:43, release.yml:37), version:bump, release (package.json:40-41; CI release.yml:63-84, QA.yaml:95 pkg-pr-new), clean, clean:cache, upli (package.json:42-44), and Husky Git hooks (.husky/pre-commit, .husky/commit-msg, .husky/post-merge, .husky/post-rebase) | Lint, format, type check, release, cleanup, dependency-upgrade, and Git-hook commands are outside the five command kinds. | other_kind |
| @heroui/react | add:component (packages/react/package.json:52), lint (:53), typecheck (:54), prepack (:61), postpack (:62) | Component scaffolding, lint, type check, and release packaging are outside the five command kinds. | other_kind |
| @heroui/styles | measure-size (packages/styles/package.json:53), clean (:54), lint (:55), prepack (:56), postpack (:57), typecheck (:58) | Bundle-size measurement, cleanup, lint, release packaging, and type check are outside the five command kinds. | other_kind |
| @heroui/storybook | lint (packages/storybook/package.json:10), typecheck (:11) | Lint and type check are outside the five command kinds. | other_kind |
| @heroui/testing | typecheck (packages/testing/package.json:19) | Type check is outside the five command kinds. | other_kind |
| @heroui/docs | lint (apps/docs/package.json:13), lint:fix (:14), typecheck (:15) | Lint and type check are outside the five command kinds. | other_kind |
| @heroui/docs | test:skills:dev (local MCP API at http://localhost:8787), trigger-mcp-extraction.yml dispatch to heroui-inc/heroui-mcp, and the heroui.com multi-zone Website app | The HeroUI MCP API server (heroui-inc/heroui-mcp) and the heroui.com website app (heroui-inc/heroui-pro) live outside this repository. | outside_repository |
| @heroui/storybook | storybook start (packages/storybook/package.json:9) and root start:storybook (package.json:24) | Broken at this commit: Storybook 10 CLI does not provide a start subcommand; no static server command is declared for storybook-static. | not_established |
| @heroui/docs | apps/docs/src/components/ai/docs-agent-tools.browser.test.ts | This test file sits outside apps/docs/vitest.config.ts:36 include glob (tests/**/*.test.{ts,tsx}) and is not executed by any declared test command. | not_established |
