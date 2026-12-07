# Blueprint (`blueprint`)

Written by `python tests/references/case_pages.py` from the references in `examples/blueprint/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/palantir/blueprint |
| commit | 1cb05f067987edbb730617f2400fa0f1b721a782 |
| licence | Apache-2.0 |
| why | pnpm and Nx monorepo of the Blueprint React UI toolkit (core, icons, colors, datetime, select, table and labs libraries, their lint and build tooling) with a webpack documentation site fed by a documentalist data compiler, a landing page, a demo app, a table dev app and a Storybook: the case proves a library-first system whose only runnable parts are browser apps and build-time generators, released from CircleCI by tag-driven npm publishing. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 57 |
| flows | 21 |
| flow steps | 82 |
| modules | 22 |
| entry points | 51 |
| routes joined to callers | 0 |
| external calls | 17 |
| stores | 8 |
| declared commands | 124 |
| proposed commands | 0 |
| environment variables | 15 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Blueprint | altro |  |  |  | The Blueprint monorepo: the React UI toolkit (core, icons, colors, datetime, select, table and labs libraries), its documentation site and data compiler, a landing page, a demo app, a table dev app, a Storybook, the build, lint and test tooling, and the CircleCI build and release automation. | . | `[{"at": "package.json:2", "has": "\"name\": \"@blueprintjs/root\""}, {"at": "package.json:5", "has": "A React UI toolkit for the web."}, {"at": "pnpm-workspace.yaml:2", "has": "packages/*"}]` |  |  |  |  |  |
| Component libraries | altro |  | Blueprint |  | The published npm libraries that a React application installs: core components and styles, icons, colors, date and time pickers, select controls, the data table and the labs incubator. | packages/core, packages/icons, packages/colors, packages/datetime, packages/datetime2, packages/select, packages/table, packages/labs | `[{"at": "scripts/pack-npm:6", "has": "packages=(\"colors\" \"core\" \"datetime\" \"datetime2\" \"icons\" \"select\" \"table\" \"labs\")"}]` |  |  |  |  |  |
| Core | altro |  | Component libraries |  | @blueprintjs/core: the core React components, their Sass styles, hooks and context, the design tokens and two class rename upgrade scripts. | packages/core | `[{"at": "packages/core/package.json:2", "has": "\"name\": \"@blueprintjs/core\""}, {"at": "packages/core/package.json:4", "has": "Core styles & components"}]` |  |  |  |  |  |
| Components | funzionalità |  | Core |  | About 50 component folders (button, popover, dialog, menu, tree, toast, forms, ...) exported from the package entry. | packages/core/src/components, packages/core/src/index.ts | `[{"at": "packages/core/src/components/button/buttons.tsx:37", "has": "export const Button"}, {"at": "packages/core/src/index.ts:19", "has": "export * from \"./components\""}]` |  |  |  |  |  |
| Core styles | funzionalità |  | Core |  | The Sass entry that compiles to lib/css/blueprint.css, importing the color variables and every component style sheet. | packages/core/src/blueprint.scss, packages/core/src/_reset.scss, packages/core/src/_typography.scss, packages/core/src/_dark-theme.scss | `[{"at": "packages/core/src/blueprint.scss:11", "has": "@import \"@blueprintjs/colors/lib/scss/colors\""}, {"at": "packages/core/package.json:9", "has": "\"style\": \"lib/css/blueprint.css\""}]` |  |  |  |  |  |
| Design tokens | funzionalità |  | Core |  | Token JSON files and the Style Dictionary configuration that build the design token style sheets before the core CSS compiles. | packages/core/src/design-tokens | `[{"at": "packages/core/src/design-tokens/sd.config.ts:1015", "has": "await sd.buildAllPlatforms()"}, {"at": "packages/core/package.json:26", "has": "\"build:tokens\": \"tsx src/design-tokens/build.ts\""}]` |  |  |  |  |  |
| Upgrade scripts | funzionalità |  | Core |  | The upgrade-blueprint-2.0.0-rename and upgrade-blueprint-3.0.0-rename bin scripts that rename props, classes and constants in a user's source tree. | packages/core/scripts | `[{"at": "packages/core/package.json:23", "has": "\"upgrade-blueprint-3.0.0-rename\": \"scripts/upgrade-blueprint-3.0.0-rename.sh\""}]` |  |  |  |  |  |
| Icons | altro |  | Component libraries |  | @blueprintjs/icons: icon components, SVG path loaders, icon fonts and CSS, generated from the SVG sources. | packages/icons | `[{"at": "packages/icons/package.json:2", "has": "\"name\": \"@blueprintjs/icons\""}]` |  |  |  |  |  |
| Icon loader | funzionalità |  | Icons |  | The Icons singleton that loads the SVG paths of an icon on demand (split by size or all at once) and the container that renders them as an svg element. | packages/icons/src/iconLoader.ts, packages/icons/src/paths-loaders, packages/icons/src/svgIconContainer.tsx | `[{"at": "packages/icons/src/iconLoader.ts:138", "has": "const paths = await loaderFn(icon, supportedSize)"}]` |  |  |  |  |  |
| Icon generator scripts | funzionalità |  | Icons |  | Node scripts that verify the icon SVGs and generate the icon fonts, path modules, React components and the name map into src/generated. | packages/icons/scripts | `[{"at": "packages/icons/scripts/common.mjs:25", "has": "export const iconResourcesDir"}, {"at": "packages/icons/package.json:37", "has": "\"generate-icon-src\""}]` |  |  |  |  |  |
| Icon SVG sources | filesystem |  | Icons |  | The 16px, 20px and next SVG files of every icon, read by the generator scripts. | resources/icons | `[{"at": "packages/icons/scripts/common.mjs:25", "has": "../../../resources/icons"}]` |  |  |  |  |  |
| Colors | altro |  | Component libraries |  | @blueprintjs/colors: the color palette as TypeScript constants and Sass variables. | packages/colors | `[{"at": "packages/colors/src/index.ts:17", "has": "export { Colors }"}]` |  |  |  |  |  |
| Datetime | altro |  | Component libraries |  | @blueprintjs/datetime: date input, date and range pickers, time picker and timezone select. | packages/datetime | `[{"at": "packages/datetime/src/index.ts:41", "has": "export { DateInput"}]` |  |  |  |  |  |
| Datetime2 | altro |  | Component libraries |  | @blueprintjs/datetime2: re-exports of the @blueprintjs/datetime APIs under their former names. | packages/datetime2 | `[{"at": "packages/datetime2/package.json:4", "has": "Re-exports of @blueprintjs/datetime APIs"}, {"at": "packages/datetime2/src/index.ts:82", "has": "from \"@blueprintjs/datetime\""}]` |  |  |  |  |  |
| Select | altro |  | Component libraries |  | @blueprintjs/select: Select, MultiSelect, Suggest and Omnibar built on the core popover and menu. | packages/select | `[{"at": "packages/select/src/components/index.ts:20", "has": "export { Select"}]` |  |  |  |  |  |
| Table | altro |  | Component libraries |  | @blueprintjs/table: the scalable interactive data table with cells, headers, regions and quadrants. | packages/table | `[{"at": "packages/table/src/table.tsx:82", "has": "export class Table"}]` |  |  |  |  |  |
| Labs | altro |  | Component libraries |  | @blueprintjs/labs: incubator for unstable components (Box, Flex). | packages/labs | `[{"at": "packages/labs/package.json:4", "has": "Incubator for unstable and in-development Blueprint components"}]` |  |  |  |  |  |
| Documentation site | applicazione |  | Blueprint | Browser | The webpack single-page documentation app published at blueprintjs.com/docs, rendering the compiled docs data with the docs theme and live examples. | packages/docs-app | `[{"at": "packages/docs-app/package.json:4", "has": "Blueprint Documentation Site"}, {"at": "packages/docs-app/src/index.html:9", "has": "<title>Blueprint – Documentation</title>"}]` |  |  |  |  |  |
| Documentation pages | schermata |  | Documentation site | Browser | The documentation pages, navigated by the URL hash, with the header, version menu and dark theme switch. | packages/docs-app/src/index.tsx, packages/docs-app/src/components/blueprintDocs.tsx, packages/docs-app/src/components/navHeader.tsx, packages/docs-app/src/blueprint.mdx, packages/docs-app/src/getting-started.mdx | `[{"at": "packages/docs-app/src/index.tsx:50", "has": "<BlueprintDocs defaultPageId=\"blueprint\" docs={docsData}"}]` |  |  |  |  |  |
| Icons page | schermata |  | Documentation site | Browser | The searchable icon list, where an icon's name is copied on click and its SVG downloaded from the context menu. | packages/docs-app/src/components/icons.tsx, packages/docs-app/src/components/iconsNext.tsx, packages/docs-app/src/components/docsIcon.tsx | `[{"at": "packages/docs-app/src/components/icons.tsx:111", "has": "<DocsIcon"}]` |  |  |  |  |  |
| Examples | funzionalità |  | Documentation site |  | About 300 live example components of core, datetime, labs, select and table, mapped by name for the @reactExample tags of the docs. | packages/docs-app/src/examples, packages/docs-app/src/tags | `[{"at": "packages/docs-app/src/tags/reactExamples.ts:48", "has": "export const reactExamples: ExampleMap"}]` |  |  |  |  |  |
| Docs theme | funzionalità |  | Documentation site |  | @blueprintjs/docs-theme: the published React theme that renders documentalist data: layout, navigator, pages, API tables, examples and the CodeSandbox button. | packages/docs-theme | `[{"at": "packages/docs-theme/package.json:4", "has": "Blueprint theme for documentalist"}, {"at": "packages/docs-theme/src/components/documentation.tsx:133", "has": "export class Documentation"}]` |  |  |  |  |  |
| Docs data compiler | funzionalità |  | Documentation site |  | @blueprintjs/docs-data: a tsx script that runs documentalist over the libraries' MDX, Sass, TypeScript and package.json files, applies nav.json and fetches npm version data, and the module that exports the result. | packages/docs-data | `[{"at": "packages/docs-data/compile-docs-data.mts:51", "has": "export async function compileDocsData"}, {"at": "packages/docs-data/src/index.js:10", "has": "docsData: require(\"./generated/docs.json\")"}]` |  |  |  |  |  |
| Theme preference | entità |  | Documentation site | Browser | The light or dark theme a reader chose on the documentation site, kept in local storage. | store:localStorage/blueprint-docs-theme | `[{"at": "packages/docs-app/src/components/blueprintDocs.tsx:43", "has": "THEME_LOCAL_STORAGE_KEY = \"blueprint-docs-theme\""}]` |  |  |  |  |  |
| Generated docs data | filesystem | external |  |  | The git-ignored packages/docs-data/src/generated folder: docs.json, nav-constants.js and npm-data.json. |  | `[{"at": "packages/docs-data/compile-docs-data.mts:40", "has": "const generatedSrcDir = resolve(cwd(), \"./src/generated\")"}]` | packages/docs-data/compile-docs-data.mts:40, .gitignore:31 |  |  |  |  |
| Landing page | applicazione |  | Blueprint | Browser | The blueprintjs.com landing page with the animated logo and component wireframes. | packages/landing-app | `[{"at": "packages/landing-app/package.json:4", "has": "Blueprint landing page"}, {"at": "packages/landing-app/src/index.html:9", "has": "<title>Blueprint – A React-based UI toolkit for the web</title>"}]` |  |  |  |  |  |
| Demo app | applicazione |  | Blueprint | Browser | A single page showing one card per component, used to check a development setup. | packages/demo-app | `[{"at": "packages/demo-app/package.json:4", "has": "Blueprint Demo App"}]` |  |  |  |  |  |
| Table dev app | applicazione |  | Blueprint | Browser | Two development pages for @blueprintjs/table: a configurable mutable table and a features page. | packages/table-dev-app | `[{"at": "packages/table-dev-app/package.json:4", "has": "Dev application for @blueprintjs/table"}, {"at": "packages/table-dev-app/src/index.html:5", "has": "<title>Blueprint Table - Home</title>"}]` |  |  |  |  |  |
| Mutable table state | entità |  | Table dev app | Browser | The options of the mutable table page, kept in session storage between reloads. | store:sessionStorage/BP_TABLE_MUTABLE_TABLE_DEV_PREVIEW | `[{"at": "packages/table-dev-app/src/mutableTable.tsx:346", "has": "BP_TABLE_MUTABLE_TABLE_DEV_PREVIEW"}]` |  |  |  |  |  |
| Storybook | applicazione |  | Blueprint | Browser | The Storybook of the libraries' stories and a design token playground, on Vite. | .storybook | `[{"at": ".storybook/main.ts:25", "has": "../packages/{core,datetime,labs,select,table}/src/**/*.stories.@(ts\|tsx)"}]` |  |  |  |  |  |
| Build tooling | altro |  | Blueprint |  | The Node and webpack build scripts every package uses. | packages/node-build-scripts, packages/webpack-build-scripts | `[{"at": "packages/node-build-scripts/package.json:4", "has": "Node.js build scripts for @blueprintjs packages"}]` |  |  |  |  |  |
| Node build scripts | funzionalità |  | Build tooling |  | @blueprintjs/node-build-scripts: the sass-compile, css-dist, generate-css-variables, assert-package-layout, es-lint and sass-lint bins. | packages/node-build-scripts | `[{"at": "packages/node-build-scripts/package.json:17", "has": "\"sass-compile\": \"./sass-compile.mjs\""}]` |  |  |  |  |  |
| Webpack build scripts | funzionalità |  | Build tooling |  | @blueprintjs/webpack-build-scripts: the base webpack configuration and dev server shared by the four apps. | packages/webpack-build-scripts | `[{"at": "packages/webpack-build-scripts/webpack.config.base.mjs:37", "has": "const DEV_PORT = env.PORT \|\| 9001"}]` |  |  |  |  |  |
| Lint rules | altro |  | Blueprint |  | The lint configuration and custom rules of the Blueprint packages and of their users. | packages/eslint-config, packages/eslint-plugin, packages/stylelint-plugin, packages/tslint-config | `[{"at": "packages/eslint-config/package.json:4", "has": "ESLint configuration for @blueprintjs packages"}]` |  |  |  |  |  |
| ESLint rules | funzionalità |  | Lint rules |  | @blueprintjs/eslint-config and @blueprintjs/eslint-plugin, used by the root eslint.config.js. | packages/eslint-config, packages/eslint-plugin | `[{"at": "packages/eslint-config/index.js:25", "has": "require(\"@blueprintjs/eslint-plugin\")"}, {"at": "eslint.config.js:19", "has": "require(\"./packages/eslint-config/index.js\")"}]` |  |  |  |  |  |
| Stylelint rules | funzionalità |  | Lint rules |  | @blueprintjs/stylelint-plugin: rules against prefix and color literals, used by the root .stylelintrc. | packages/stylelint-plugin | `[{"at": ".stylelintrc:7", "has": "@blueprintjs/stylelint-plugin"}]` |  |  |  |  |  |
| TSLint rules | funzionalità |  | Lint rules |  | @blueprintjs/tslint-config: the deprecated private TSLint configuration and rules, still tested. | packages/tslint-config | `[{"at": "packages/tslint-config/package.json:9", "has": "tslint --rules-dir ./lib/rules --test"}]` |  |  |  |  |  |
| Test helpers | altro |  | Blueprint |  | @blueprintjs/test-commons: the Vitest setup files and test utilities of the library packages. | packages/test-commons | `[{"at": "packages/test-commons/package.json:5", "has": "Common utilities for tests in @blueprintjs packages"}, {"at": "packages/core/vitest.config.mts:16", "has": "setupFiles: \"@blueprintjs/test-commons/vitest.setup\""}]` |  |  |  |  |  |
| Release scripts | altro |  | Blueprint |  | Bash and Node scripts that pack the libraries and publish the packages tagged at HEAD to npm. | scripts | `[{"at": "scripts/publish-npm-semver-tagged:10", "has": "get-publishable-paths-from-semver-tags.mjs"}]` |  |  |  |  |  |
| Site staging folder | filesystem |  | Blueprint |  | The site/ folder where the landing page, documentation and Storybook builds are copied, previewed and pushed to the gh-pages branch; holds the old v1 and v2 docs builds. | site | `[{"at": "package.json:15", "has": "\"copy:docs-app\": \"cp -rf packages/docs-app/dist/ site/docs\""}]` |  |  |  |  |  |
| Package build output | filesystem | external |  |  | The git-ignored lib folders of the libraries and dist folders of the apps that the compile, dist and bundle targets write. |  | `[{"at": "packages/node-build-scripts/src/sass/sassCompileFile.mjs:32", "has": "fs.outputFileSync(outputFilepath, result.css"}]` | nx.json:5, nx.json:76, .gitignore:29 |  |  |  |  |
| Generated icon sources | filesystem | external |  |  | The git-ignored packages/icons/src/generated folder of icon paths, components, fonts and Sass variables. |  | `[{"at": "packages/icons/scripts/common.mjs:62", "has": "export const generatedSrcDir"}]` | packages/icons/scripts/common.mjs:62, .gitignore:31 |  |  |  |  |
| Developer | attore | external |  |  | A contributor who installs, compiles and runs the dev servers and Storybook, or a user who runs the upgrade scripts on an application. |  | `[{"at": "README.md:112", "has": "Run `pnpm dev` from the root directory"}]` | README.md:112, package.json:19 |  |  |  |  |
| Site visitor | attore | external |  |  | A person reading blueprintjs.com and its documentation. |  | `[{"at": "site/CNAME:1", "has": "blueprintjs.com"}]` | site/CNAME:1, packages/docs-app/src/index.html:9 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs the documentation site, the landing page, the dev apps, Storybook and every application built with the libraries. |  | `[{"at": "packages/webpack-build-scripts/webpack.config.base.mjs:143", "has": "port: DEV_PORT"}]` | .browserslistrc, packages/webpack-build-scripts/webpack.config.base.mjs:140 |  |  |  |  |
| Caller application | applicazione | external |  |  | Any React 18 or 19 application that installs the libraries, imports their components and loads their style sheets. |  | `[{"at": "packages/core/package.json:64", "has": "\"react\": \"18 \|\| 19\""}]` | packages/core/package.json:62, packages/core/package.json:9 | piattaforma di integrazione | React application that renders Blueprint components | in-process imports of the published packages and their CSS |  |
| Project files | filesystem | external |  |  | The TypeScript, Sass and Less files of a user's project, rewritten in place by the upgrade scripts. |  | `[{"at": "packages/core/scripts/upgrade-blueprint-3.0.0-rename.sh:3", "has": "DEFAULT_INCLUDE='*.{ts,tsx,scss,less}'"}]` | packages/core/scripts/upgrade-blueprint-3.0.0-rename.sh:124 |  |  |  |  |
| npm | servizio o API | external |  |  | registry.npmjs.org: receives the published @blueprintjs packages and returns their versions and dist-tags to the docs data compiler. |  | `[{"at": "packages/docs-data/compile-docs-data.mts:148", "has": "await packageJson(packageName, { allVersions: true })"}]` | scripts/circle-publish-npm:28, packages/docs-data/compile-docs-data.mts:148 | provider | package registry and source of published version data | pnpm publish from CI, and registry metadata through the package-json library | npm |
| CodeSandbox | servizio o API | external |  |  | Opens a documentation example as an editable sandbox in a new tab. |  | `[{"at": "packages/docs-theme/src/components/codeExample.tsx:96", "has": "https://codesandbox.io/api/v1/sandboxes/define"}]` | packages/docs-theme/src/components/codeExample.tsx:96 | piattaforma di integrazione | online editor for documentation examples | HTML form POST to the sandbox define API | codesandbox |
| GitHub | servizio o API | external |  |  | Hosts palantir/blueprint: the icon page downloads raw SVGs from it, the release reads its tags and the preview workflow comments on its pull requests. |  | `[{"at": "packages/docs-app/src/components/docsIcon.tsx:34", "has": "https://raw.githubusercontent.com/palantir/blueprint/develop/resources/icons"}]` | packages/docs-app/src/components/docsIcon.tsx:34, .github/workflows/preview-comment.yml:110 | provider | source repository, raw icon files and pull request comments | raw file downloads, git tags and REST API calls through gh | github |
| Github Pages | servizio o API | external |  |  | Serves the landing page, the documentation and Storybook at blueprintjs.com. |  | `[{"at": "package.json:18", "has": "\"deploy:site\": \"gh-pages -d site -b gh-pages\""}]` | package.json:18, site/CNAME:1 | provider | hosting of blueprintjs.com | the gh-pages tool pushes the site folder to the gh-pages branch | github.pages |
| CircleCI | servizio o API | external |  |  | Runs the compile, lint, test, dist, Chromatic, preview, pack and npm publish jobs. |  | `[{"at": ".circleci/config.yml:272", "has": "compile_lint_test_dist_deploy:"}]` | .circleci/config.yml:271, .github/workflows/preview-comment.yml:41 | provider | CI and release runner | pipelines on every push with persisted workspaces, artifacts and an npm OIDC token | circleci |
| Github Actions | servizio o API | external |  |  | Runs the workflow that turns a successful CircleCI deploy-preview status into a pull request comment. |  | `[{"at": ".github/workflows/preview-comment.yml:16", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/preview-comment.yml:7 | provider | runner of the preview comment workflow | workflow on commit status events | github.actions |
| Chromatic | servizio o API | external |  |  | Compares the stories of each develop build with the accepted baselines. |  | `[{"at": ".circleci/config.yml:236", "has": "pnpm exec chromatic --storybook-build-dir storybook-static"}]` | chromatic.config.json, .circleci/config.yml:236 | provider | visual regression testing of the Storybook | chromatic CLI uploading the built storybook-static from CI | chromatic |
| Policy bot | servizio o API | external |  |  | Palantir's policy-bot, which decides which approvals a pull request needs from .policy.yml. |  | `[{"at": ".circleci/config.yml:31", "has": "https://policy-bot.general.dmz.palantir.tech/api/validate"}]` | .circleci/config.yml:31, .policy.yml | provider | pull request approval policy | policy file validated over HTTPS in CI and read by the bot |  |
| Autorelease | servizio o API | external |  |  | Palantir's autorelease bot, which releases changed package groups from changelog entries and tags them. |  | `[{"at": ".palantir/autorelease.yml:12", "has": "release_recommended_groups: true"}]` | .palantir/autorelease.yml:1, .palantir/changelog.yml:1 | provider | release versioning and tagging | repository configuration read by the bot, which bumps versions and pushes package tags |  |
| Dependabot | servizio o API | external |  |  | Opens weekly grouped npm dependency update pull requests. |  | `[{"at": ".github/dependabot.yml:7", "has": "package-ecosystem: \"npm\""}]` | .github/dependabot.yml | provider | dependency update bot | repository configuration read by the bot | dependabot |

## 4. Flows

### Component rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Components, Datetime, Select, Table, Icon loader, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Caller application | a React tree renders a Blueprint component |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | elements with Blueprint classes and icons in the document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Components | component props | chiama | packages/core/src/index.ts:19 | export * from "./components" |
| 2 | Caller application | Datetime | date input and picker props | chiama | packages/datetime/src/index.ts:41 | export { DateInput |
| 3 | Caller application | Select | items, renderer and selection handlers | chiama | packages/select/src/components/index.ts:20 | export { Select |
| 4 | Caller application | Table | row count, columns and cell renderers | chiama | packages/table/src/table.tsx:82 | export class Table |
| 5 | Datetime | Components | popover and input group props | chiama | packages/datetime/src/components/date-input/dateInput.tsx:27 | PopoverNext |
| 6 | Select | Components | popover, menu and input props | chiama | packages/select/src/components/select/select.tsx:35 | from "@blueprintjs/core" |
| 7 | Table | Components | context menu, hotkeys and overlay props | chiama | packages/table/src/table.tsx:27 | from "@blueprintjs/core" |
| 8 | Components | Icon loader | icon name and size | chiama | packages/core/src/components/icon/icon.tsx:141 | Icons.load(icon, size) |
| 9 | Components | Browser | DOM elements with Blueprint class names | scrive | packages/core/src/components/button/buttons.tsx:104 | Classes.BUTTON |
| 10 | Icon loader | Browser | svg element with the icon paths | scrive | packages/icons/src/svgIconContainer.tsx:101 | <svg data-icon={iconName} |

### Documentation reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Generated docs data, Documentation pages, Docs theme, Examples, Components, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | opens blueprintjs.com/docs or follows a navigation link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | the documentation page with its live examples |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Documentation pages | opening the documentation | attiva | packages/docs-app/src/index.tsx:50 | <BlueprintDocs |
| 2 | Generated docs data | Documentation pages | pages, navigation and package versions | legge | packages/docs-app/src/index.tsx:19 | import { docsData } from "@blueprintjs/docs-data" |
| 3 | Documentation pages | Docs theme | docs data, header and tag renderers | chiama | packages/docs-app/src/components/blueprintDocs.tsx:104 | <Documentation |
| 4 | Site visitor | Docs theme | navigation through the URL hash | attiva | packages/docs-theme/src/components/documentation.tsx:275 | window.addEventListener("hashchange", this.handleHashChange) |
| 5 | Docs theme | Examples | name of an @reactExample tag | chiama | packages/docs-theme/src/tags/reactExample.tsx:48 | this.examples[exampleName] |
| 6 | Examples | Components | live example props | chiama | packages/docs-app/src/examples/core-examples/alertExample.tsx:19 | from "@blueprintjs/core" |
| 7 | Docs theme | Browser | the rendered page | scrive | packages/docs-theme/src/components/documentation.tsx:241 | <Page |

### Example opening in CodeSandbox

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Site visitor, Examples, Docs theme, CodeSandbox |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | Open in CodeSandbox button of a code example |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CodeSandbox | a new sandbox with the example opened in a new tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Examples | Docs theme | example source and preview code | chiama | packages/docs-app/src/examples/labs-examples/boxExamples.tsx:16 | <CodeExample previewCode={BoxBasicPreview} sourceCode={BoxBasicCode} |
| 2 | Site visitor | Docs theme | click on Open in CodeSandbox | attiva | packages/docs-theme/src/components/codeExample.tsx:101 | aria-label="Open in CodeSandbox" |
| 3 | Docs theme | CodeSandbox | sandbox files as compressed form parameters | chiama | packages/docs-theme/src/components/codeExample.tsx:96 | https://codesandbox.io/api/v1/sandboxes/define |

### Icon download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Icons page, GitHub, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | Download 16px or 20px SVG in an icon's context menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | the icon's SVG file downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Icons page | context menu download of an icon | attiva | packages/docs-app/src/components/docsIcon.tsx:43 | <ContextMenu className="docs-icon-container" |
| 2 | Icons page | GitHub | request for the raw 16px or 20px SVG | chiama | packages/docs-app/src/components/docsIcon.tsx:36 | download(`${GITHUB_RAW_PATH}/${iconSize}px/${iconName}.svg`) |
| 3 | GitHub | Browser | the SVG file | trasferisce | packages/docs-app/src/components/docsIcon.tsx:34 | raw.githubusercontent.com |

### Documentation theme switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Documentation pages, Theme preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | dark theme switch in the header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme preference | blueprint-docs-theme saved in local storage and applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Documentation pages | dark theme toggle | attiva | packages/docs-app/src/components/blueprintDocs.tsx:90 | onToggleDark={this.handleToggleDark} |
| 2 | Documentation pages | Theme preference | the theme class name | scrive | packages/docs-app/src/components/blueprintDocs.tsx:58 | localStorage.setItem(THEME_LOCAL_STORAGE_KEY, themeName) |
| 3 | Theme preference | Documentation pages | the saved theme at the next visit | legge | packages/docs-app/src/components/blueprintDocs.tsx:53 | localStorage.getItem(THEME_LOCAL_STORAGE_KEY) |

### Class name upgrade

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Upgrade scripts, Project files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | runs an upgrade-blueprint rename bin in an application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Project files | source files rewritten in place |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Upgrade scripts | upgrade-blueprint-3.0.0-rename with path and globs | attiva | packages/core/package.json:23 | upgrade-blueprint-3.0.0-rename |
| 2 | Upgrade scripts | Project files | renamed props, classes and enum constants | scrive | packages/core/scripts/upgrade-blueprint-3.0.0-rename.sh:124 | perl -p -i -e |

### Component story browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Storybook, Components, Icon loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm storybook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Storybook | stories of core components in the browser on port 6006 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Storybook | pnpm storybook | attiva | package.json:37 | "storybook": "storybook dev -p 6006" |
| 2 | Components | Storybook | the stories of the library sources | legge | .storybook/main.ts:25 | ../packages/{core,datetime,labs,select,table}/src/**/*.stories |
| 3 | Storybook | Icon loader | load of every icon before the stories render | chiama | .storybook/preview.tsx:10 | import { Icons } from "../packages/icons/src/iconLoader" |

### Demo app browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Demo app, Components, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm dev:demo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | every component rendered on port 9002 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Demo app | pnpm dev:demo | attiva | package.json:25 | "dev:demo": "nx run @blueprintjs/demo-app:dev" |
| 2 | Demo app | Components | example props of each card | chiama | packages/demo-app/src/examples/ButtonExample.tsx:19 | import { Button, Intent } from "@blueprintjs/core" |
| 3 | Demo app | Browser | the page of example cards | scrive | packages/demo-app/src/index.tsx:32 | root.render( |

### Table feature preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Table dev app, Table, Mutable table state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm dev:table |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mutable table state | options kept in session storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Table dev app | pnpm dev:table | attiva | package.json:24 | "dev:table" |
| 2 | Table dev app | Table | table, column and cell props | chiama | packages/table-dev-app/src/features.tsx:40 | from "@blueprintjs/table" |
| 3 | Table dev app | Mutable table state | the chosen table options | scrive | packages/table-dev-app/src/mutableTable.tsx:396 | this.stateStore.set(this.state) |
| 4 | Mutable table state | Table dev app | options restored on reload | legge | packages/table-dev-app/src/mutableTable.tsx:347 | this.stateStore.getWithDefaults(DEFAULT_STATE) |

### Landing page viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Site visitor, Landing page, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site visitor | opens the landing page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | the landing page with the animated logo |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Landing page | opening blueprintjs.com | attiva | packages/landing-app/src/index.html:40 | <canvas id="pt-logo"></canvas> |
| 2 | Landing page | Browser | the animated logo drawn on two canvases | scrive | packages/landing-app/src/index.tsx:24 | initializeLogo( |

### Docs data compilation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docs data compiler, Component libraries, npm, Generated docs data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm docs-data, or the compile-docs CI job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated docs data | src/generated rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docs data compiler | pnpm docs-data | attiva | package.json:27 | "docs-data": "nx compile @blueprintjs/docs-data" |
| 2 | Component libraries | Docs data compiler | MDX pages, KSS comments in Sass, TypeScript APIs and package.json files | legge | packages/docs-data/compile-docs-data.mts:95 | documentalist.documentGlobs( |
| 3 | Docs data compiler | npm | request for all versions and dist-tags of each library | chiama | packages/docs-data/compile-docs-data.mts:148 | packageJson(packageName, { allVersions: true }) |
| 4 | Docs data compiler | Generated docs data | docs.json, nav-constants.js and npm-data.json | scrive | packages/docs-data/compile-docs-data.mts:110 | writeFileSync(docsDataFilePath, content) |

### Icon source generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Icon generator scripts, Icon SVG sources, Generated icon sources |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm compile, or the type-check-icons CI job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated icon sources | src/generated rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Icon generator scripts | pnpm compile in packages/icons | attiva | packages/icons/package.json:23 | icons:verify |
| 2 | Icon SVG sources | Icon generator scripts | 16px, 20px and next SVG files | legge | packages/icons/scripts/extractPathsFromResourceSvg.mjs:35 | readFileSync(svgPath, "utf-8") |
| 3 | Icon generator scripts | Generated icon sources | path modules, icon components, fonts and Sass variables | scrive | packages/icons/scripts/common.mjs:130 | writeFileSync(outputPath, contents) |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Node build scripts, Component libraries, Package build output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm compile, or the compile CI job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Package build output | lib folders of every library |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Node build scripts | pnpm compile and pnpm dist through Nx | attiva | package.json:12 | "compile": "nx run-many -t compile" |
| 2 | Component libraries | Node build scripts | Sass entry files | legge | packages/node-build-scripts/sass-compile.mjs:72 | fs.readdirSync(inputFolder) |
| 3 | Node build scripts | Package build output | compiled CSS and source maps in lib/css | scrive | packages/node-build-scripts/src/sass/sassCompileFile.mjs:32 | fs.outputFileSync(outputFilepath, result.css |

### Application bundling

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Webpack build scripts, Documentation site, Landing page, Demo app, Table dev app, Package build output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm bundle, or pnpm dist in the dist CI job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Package build output | dist folders of the four apps |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Documentation site | pnpm bundle through Nx | attiva | package.json:11 | "bundle": "nx run-many -t bundle" |
| 2 | Developer | Landing page | pnpm bundle through Nx | attiva | packages/landing-app/package.json:7 | "bundle": "webpack" |
| 3 | Developer | Demo app | pnpm bundle through Nx | attiva | packages/demo-app/package.json:7 | "bundle": "webpack" |
| 4 | Developer | Table dev app | pnpm bundle through Nx | attiva | packages/table-dev-app/package.json:7 | "bundle": "webpack" |
| 5 | Webpack build scripts | Documentation site | base webpack configuration | legge | packages/docs-app/webpack.config.mjs:23 | import { baseConfig } from "@blueprintjs/webpack-build-scripts" |
| 6 | Webpack build scripts | Landing page | base webpack configuration | legge | packages/landing-app/webpack.config.mjs:22 | import { baseConfig } from "@blueprintjs/webpack-build-scripts" |
| 7 | Webpack build scripts | Demo app | base webpack configuration | legge | packages/demo-app/webpack.config.mjs:22 | import { baseConfig } from "@blueprintjs/webpack-build-scripts" |
| 8 | Webpack build scripts | Table dev app | base webpack configuration | legge | packages/table-dev-app/webpack.config.mjs:22 | import { baseConfig } from "@blueprintjs/webpack-build-scripts" |
| 9 | Documentation site | Package build output | docs-app bundle in dist | scrive | packages/docs-app/webpack.config.mjs:60 | path: resolve(cwd(), "./dist") |
| 10 | Landing page | Package build output | landing bundle in dist | scrive | packages/landing-app/webpack.config.mjs:48 | path: resolve(cwd(), "./dist") |
| 11 | Demo app | Package build output | demo bundle in dist | scrive | packages/demo-app/webpack.config.mjs:34 | path: resolve(cwd(), "./dist") |
| 12 | Table dev app | Package build output | table dev bundles in dist | scrive | packages/table-dev-app/webpack.config.mjs:35 | path: resolve(cwd(), "./dist") |

### Website publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package build output, Site staging folder, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pnpm site, then pnpm deploy:site |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | blueprintjs.com updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Site staging folder | pnpm site | attiva | package.json:33 | "site": "npm-run-all site:clean -p 'copy:*' -s serve" |
| 2 | Package build output | Site staging folder | docs, landing and Storybook builds | trasferisce | package.json:15 | cp -rf packages/docs-app/dist/ site/docs |
| 3 | Site staging folder | Github Pages | the site folder pushed to the gh-pages branch | trasferisce | package.json:18 | gh-pages -d site -b gh-pages |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CircleCI, Policy bot, Component libraries, Docs data compiler, Lint rules |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to any branch or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CircleCI | job results, JUnit reports and artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CircleCI | push of a branch | attiva | .circleci/config.yml:272 | compile_lint_test_dist_deploy: |
| 2 | CircleCI | Policy bot | .policy.yml to validate | chiama | .circleci/config.yml:31 | policy-bot.general.dmz.palantir.tech/api/validate |
| 3 | CircleCI | Component libraries | compile and the sharded test runs | chiama | .circleci/config.yml:66 | pnpm compile --parallel=7 --exclude @blueprintjs/docs-data |
| 4 | CircleCI | Docs data compiler | uncached docs data compilation and its tests | chiama | .circleci/config.yml:83 | pnpm nx compile @blueprintjs/docs-data --excludeTaskDependencies |
| 5 | CircleCI | Lint rules | pnpm lint over every package | chiama | .circleci/config.yml:118 | command: pnpm lint |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Autorelease, GitHub, CircleCI, Release scripts, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Autorelease | a release of changed package groups tags the release commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | npm | new versions of the tagged packages published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Autorelease | GitHub | version bump commit and package tags | scrive | .palantir/autorelease.yml:12 | release_recommended_groups: true |
| 2 | CircleCI | Release scripts | deploy-npm job on develop, next or release branches | attiva | .circleci/config.yml:269 | ./scripts/publish-npm-semver-tagged |
| 3 | GitHub | Release scripts | tags that point at HEAD | legge | scripts/get-publishable-paths-from-semver-tags.mjs:19 | execFile("git", ["tag", "--points-at" |
| 4 | Release scripts | npm | each tagged public package | chiama | scripts/circle-publish-npm:28 | pnpm publish --access public |

### Visual regression testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CircleCI, Storybook, Chromatic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CircleCI | push to develop, or a pipeline with run-chromatic |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chromatic | changed stories compared with the baselines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CircleCI | Storybook | Storybook build in the dist job | attiva | .circleci/config.yml:136 | pnpm build-storybook |
| 2 | Storybook | Chromatic | the built storybook-static | trasferisce | .circleci/config.yml:236 | --storybook-build-dir storybook-static |

### Preview links comment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CircleCI, Github Actions, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CircleCI | deploy-preview job succeeds and posts a status |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | preview links comment created or updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CircleCI | Github Actions | successful deploy-preview commit status | attiva | .github/workflows/preview-comment.yml:7 | on: status |
| 2 | Github Actions | CircleCI | workflow, job and pipeline lookups | chiama | .github/workflows/preview-comment.yml:41 | https://circleci.com/api/v2/workflow/$workflow_id |
| 3 | Github Actions | GitHub | pull request comment with the artifact links | chiama | .github/workflows/preview-comment.yml:110 | gh api "repos/$repo/issues/$pr/comments" |

### Dependency update pull requests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | weekly schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | update pull requests opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | GitHub | grouped npm update pull requests | scrive | .github/dependabot.yml:7 | package-ecosystem: "npm" |

### Commit checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, ESLint rules, Stylelint rules |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | git commit runs pnpm exec lint-staged from the husky hook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | ESLint rules | fixed or rejected staged files |
| state change | Stylelint rules | fixed or rejected staged files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | ESLint rules | staged TypeScript files on git commit | attiva | package.json:82 | "*.{ts,tsx}": "eslint --fix --max-warnings 0" |
| 2 | Developer | Stylelint rules | staged Sass files on git commit | attiva | package.json:83 | "*.scss": "stylelint --fix --custom-syntax postcss-scss" |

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
| npm-package | packages/colors | packages/colors/package.json |
| npm-package | packages/core | packages/core/package.json |
| npm-package | packages/datetime | packages/datetime/package.json |
| npm-package | packages/datetime2 | packages/datetime2/package.json |
| npm-package | packages/demo-app | packages/demo-app/package.json |
| npm-package | packages/docs-app | packages/docs-app/package.json |
| npm-package | packages/docs-data | packages/docs-data/package.json |
| npm-package | packages/docs-theme | packages/docs-theme/package.json |
| npm-package | packages/eslint-config | packages/eslint-config/package.json |
| npm-package | packages/eslint-plugin | packages/eslint-plugin/package.json |
| npm-package | packages/icons | packages/icons/package.json |
| npm-package | packages/labs | packages/labs/package.json |
| npm-package | packages/landing-app | packages/landing-app/package.json |
| npm-package | packages/node-build-scripts | packages/node-build-scripts/package.json |
| npm-package | packages/select | packages/select/package.json |
| npm-package | packages/stylelint-plugin | packages/stylelint-plugin/package.json |
| npm-package | packages/table | packages/table/package.json |
| npm-package | packages/table-dev-app | packages/table-dev-app/package.json |
| npm-package | packages/test-commons | packages/test-commons/package.json |
| npm-package | packages/tslint-config | packages/tslint-config/package.json |
| npm-package | packages/webpack-build-scripts | packages/webpack-build-scripts/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | note | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @blueprintjs/root | web | . | pnpm | package.json | pnpm-lock.yaml | typescript, tsx, javascript, shell, yaml | `[{"tool": "pnpm", "version": "12.21.0", "declared_in": "package.json:6"}, {"tool": "pnpm", "version": "12.21.0", "declared_in": "package.json:71"}, {"tool": "node", "version": ">=24.14.1", "declared_in": "package.json:72"}, {"tool": "node", "version": "v24.14.1", "declared_in": ".nvmrc:1"}, {"tool": "node", "version": "24.14.1", "declared_in": ".circleci/config.yml:10"}]` | pnpm workspace, nx, lerna-lite, storybook, vite, vitest, chromatic, husky, lint-staged, eslint, stylelint, prettier, gh-pages, http-server, circleci, github-actions, dependabot | the private root of the workspace: Nx scripts that run a target over every package, the Storybook, the root Vitest projects file, lint-staged, the site staging and the release scripts of scripts/ | yes | Private root of the pnpm and Nx workspace: scripts that run a target over every package, the root Vitest projects file and the Storybook of the component libraries. |
| @blueprintjs/colors | library | packages/colors | pnpm | packages/colors/package.json | pnpm-lock.yaml | typescript, scss |  | typescript, sass |  | no | Blueprint color definitions as TypeScript constants and Sass/CSS variables. |
| @blueprintjs/core | cli | packages/core | pnpm | packages/core/package.json | pnpm-lock.yaml | typescript, tsx, scss, shell, mdx |  | react, floating-ui, popper.js, react-transition-group, sass, style-dictionary, vitest, jsdom, testing-library, enzyme |  | yes | Core styles and React components of Blueprint, published with two upgrade-blueprint rename scripts as binaries. |
| @blueprintjs/datetime | library | packages/datetime | pnpm | packages/datetime/package.json | pnpm-lock.yaml | typescript, tsx, scss, mdx |  | react, react-day-picker, date-fns, date-fns-tz, sass, vitest, jsdom, testing-library, enzyme |  | no | React components for interacting with dates and times. |
| @blueprintjs/datetime2 | library | packages/datetime2 | pnpm | packages/datetime2/package.json | pnpm-lock.yaml | typescript, scss |  | react, react-day-picker, date-fns, sass |  | no | Re-exports of the @blueprintjs/datetime APIs. |
| @blueprintjs/demo-app | web | packages/demo-app | pnpm | packages/demo-app/package.json | pnpm-lock.yaml | typescript, tsx, scss, html |  | react, webpack, webpack-dev-server |  | yes | Demo web app that renders the Blueprint components, bundled and served by webpack. |
| @blueprintjs/docs-app | web | packages/docs-app | pnpm | packages/docs-app/package.json | pnpm-lock.yaml | typescript, tsx, scss, mdx, html |  | react, webpack, webpack-dev-server, monaco-editor, date-fns, moment, chroma-js, popper.js, react-transition-group, downloadjs |  | yes | The Blueprint documentation site, a webpack React app fed by the docs data. |
| @blueprintjs/docs-data | library | packages/docs-data | pnpm | packages/docs-data/package.json | pnpm-lock.yaml | typescript, javascript, json |  | documentalist, marked, package-json, semver, tsx, vitest |  | no | Documentalist data of the packages (docs and npm data), generated by a compile script and exported to the documentation site. |
| @blueprintjs/docs-theme | library | packages/docs-theme | pnpm | packages/docs-theme/package.json | pnpm-lock.yaml | typescript, tsx, scss |  | react, documentalist, lz-string, fuzzaldrin-plus, sass |  | no | Blueprint theme for documentalist: the React components that render the documentation. |
| @blueprintjs/eslint-config | library | packages/eslint-config | pnpm | packages/eslint-config/package.json | pnpm-lock.yaml | javascript |  | eslint, typescript-eslint, eslint-plugin-react, eslint-plugin-import, eslint-plugin-jsdoc, eslint-plugin-jsx-a11y |  | no | ESLint configuration for @blueprintjs packages. |
| @blueprintjs/eslint-plugin | plugin | packages/eslint-plugin | pnpm | packages/eslint-plugin/package.json | pnpm-lock.yaml | typescript |  | eslint, typescript-eslint, vitest |  | no | ESLint rules for use with @blueprintjs packages. |
| @blueprintjs/icons | library | packages/icons | pnpm | packages/icons/package.json | pnpm-lock.yaml | typescript, tsx, javascript, scss, handlebars, shell, mdx |  | react, fantasticon, handlebars, svgo, sass, vitest, jsdom |  | no | Components, fonts, icons and CSS files for creating and displaying icons. |
| @blueprintjs/labs | library | packages/labs | pnpm | packages/labs/package.json | pnpm-lock.yaml | typescript, tsx, scss, mdx |  | react, sass, vitest, jsdom, testing-library |  | no | Incubator for unstable and in-development Blueprint components. |
| @blueprintjs/landing-app | web | packages/landing-app | pnpm | packages/landing-app/package.json | pnpm-lock.yaml | typescript, tsx, scss, html, svg |  | react, webpack, webpack-dev-server |  | yes | The Blueprint landing page, a webpack React app. |
| @blueprintjs/node-build-scripts | cli | packages/node-build-scripts | pnpm | packages/node-build-scripts/package.json | pnpm-lock.yaml | javascript, typescript, scss | `[{"tool": "node", "version": ">=20.11", "declared_in": "packages/node-build-scripts/package.json:55"}]` | sass, postcss, autoprefixer, stylelint, eslint, svgo, chokidar, yargs, vitest |  | yes | Node.js build scripts for @blueprintjs packages: command lines that compile and lint Sass, run ESLint, generate CSS variables and check package layout. |
| @blueprintjs/select | library | packages/select | pnpm | packages/select/package.json | pnpm-lock.yaml | typescript, tsx, scss, mdx |  | react, sass, vitest, jsdom, testing-library, enzyme |  | no | React components related to selecting items from a list. |
| @blueprintjs/stylelint-plugin | plugin | packages/stylelint-plugin | pnpm | packages/stylelint-plugin/package.json | pnpm-lock.yaml | typescript, scss |  | stylelint, postcss, vitest |  | no | Stylelint rules for use with @blueprintjs packages. |
| @blueprintjs/table | library | packages/table | pnpm | packages/table/package.json | pnpm-lock.yaml | typescript, tsx, scss, mdx |  | react, sass, vitest, jsdom, testing-library, enzyme |  | no | Scalable interactive table component for React. |
| @blueprintjs/table-dev-app | web | packages/table-dev-app | pnpm | packages/table-dev-app/package.json | pnpm-lock.yaml | typescript, tsx, scss, html |  | react, webpack, webpack-dev-server |  | yes | Dev web application for @blueprintjs/table, served by webpack. |
| @blueprintjs/test-commons | library | packages/test-commons | pnpm | packages/test-commons/package.json | pnpm-lock.yaml | typescript, javascript |  | vitest, jsdom, testing-library, enzyme |  | no | Common utilities and Vitest setup files for tests in @blueprintjs packages. |
| @blueprintjs/tslint-config | plugin | packages/tslint-config | pnpm | packages/tslint-config/package.json | pnpm-lock.yaml | typescript, javascript |  | tslint, tslint-react |  | no | TSLint configuration and custom rules for @blueprintjs packages. |
| @blueprintjs/webpack-build-scripts | library | packages/webpack-build-scripts | pnpm | packages/webpack-build-scripts/package.json | pnpm-lock.yaml | javascript | `[{"tool": "node", "version": ">=20.11", "declared_in": "packages/webpack-build-scripts/package.json:45"}]` | webpack, webpack-dev-server, swc, react-refresh, sass, postcss, css-loader, mini-css-extract-plugin, terser, fork-ts-checker |  | no | Base webpack configuration imported by the webpack configs of the Blueprint apps. |

## 7. Edges between modules

| kind | from | to | declared_in | at |
| --- | --- | --- | --- | --- |
| source path import | @blueprintjs/root | @blueprintjs/eslint-config | eslint.config.js:19 | eslint.config.js:19 |
| lint plugin by package name | @blueprintjs/root | @blueprintjs/stylelint-plugin | .stylelintrc:7 | .stylelintrc:7 |
| source alias | @blueprintjs/root | @blueprintjs/core | .storybook/main.ts:42, .storybook/tsconfig.json:13 | .storybook/preview.tsx:8 |
| source alias | @blueprintjs/root | @blueprintjs/datetime | .storybook/main.ts:43, .storybook/tsconfig.json:14 |  |
| source alias | @blueprintjs/root | @blueprintjs/icons | .storybook/main.ts:45, .storybook/tsconfig.json:15 | .storybook/preview.tsx:10 |
| source alias | @blueprintjs/root | @blueprintjs/labs | .storybook/main.ts:46, .storybook/tsconfig.json:16 |  |
| source alias | @blueprintjs/root | @blueprintjs/select | .storybook/main.ts:47, .storybook/tsconfig.json:17 |  |
| source alias | @blueprintjs/root | @blueprintjs/table | .storybook/main.ts:48, .storybook/tsconfig.json:18 |  |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/datetime | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/datetime2 | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/icons | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/select | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/table | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/labs | packages/docs-data/compile-docs-data.mts:28 | packages/docs-data/compile-docs-data.mts:95 |
| documentation source read | @blueprintjs/docs-data | @blueprintjs/docs-app | packages/docs-data/compile-docs-data.mts:31 | packages/docs-data/compile-docs-data.mts:96 |
| workspace dev dependency | @blueprintjs/colors | @blueprintjs/node-build-scripts | packages/colors/package.json:32 |  |
| workspace dependency | @blueprintjs/core | @blueprintjs/colors | packages/core/package.json:52 |  |
| workspace dependency | @blueprintjs/core | @blueprintjs/icons | packages/core/package.json:53 |  |
| workspace dev dependency | @blueprintjs/core | @blueprintjs/node-build-scripts | packages/core/package.json:73 |  |
| workspace dev dependency | @blueprintjs/core | @blueprintjs/stylelint-plugin | packages/core/package.json:74 |  |
| workspace dev dependency | @blueprintjs/core | @blueprintjs/test-commons | packages/core/package.json:75 |  |
| workspace dependency | @blueprintjs/datetime | @blueprintjs/core | packages/datetime/package.json:40 |  |
| workspace dependency | @blueprintjs/datetime | @blueprintjs/icons | packages/datetime/package.json:41 |  |
| workspace dependency | @blueprintjs/datetime | @blueprintjs/select | packages/datetime/package.json:42 |  |
| workspace dev dependency | @blueprintjs/datetime | @blueprintjs/colors | packages/datetime/package.json:61 |  |
| workspace dev dependency | @blueprintjs/datetime | @blueprintjs/node-build-scripts | packages/datetime/package.json:62 |  |
| workspace dev dependency | @blueprintjs/datetime | @blueprintjs/stylelint-plugin | packages/datetime/package.json:63 |  |
| workspace dev dependency | @blueprintjs/datetime | @blueprintjs/test-commons | packages/datetime/package.json:64 |  |
| workspace dependency | @blueprintjs/datetime2 | @blueprintjs/colors | packages/datetime2/package.json:36 |  |
| workspace dependency | @blueprintjs/datetime2 | @blueprintjs/core | packages/datetime2/package.json:37 |  |
| workspace dependency | @blueprintjs/datetime2 | @blueprintjs/datetime | packages/datetime2/package.json:38 |  |
| workspace dependency | @blueprintjs/datetime2 | @blueprintjs/icons | packages/datetime2/package.json:39 |  |
| workspace dev dependency | @blueprintjs/datetime2 | @blueprintjs/colors | packages/datetime2/package.json:55 |  |
| workspace dev dependency | @blueprintjs/datetime2 | @blueprintjs/node-build-scripts | packages/datetime2/package.json:56 |  |
| workspace dev dependency | @blueprintjs/datetime2 | @blueprintjs/stylelint-plugin | packages/datetime2/package.json:57 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/core | packages/demo-app/package.json:20 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/datetime | packages/demo-app/package.json:21 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/icons | packages/demo-app/package.json:22 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/labs | packages/demo-app/package.json:23 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/select | packages/demo-app/package.json:24 |  |
| workspace dependency | @blueprintjs/demo-app | @blueprintjs/table | packages/demo-app/package.json:25 |  |
| workspace dev dependency | @blueprintjs/demo-app | @blueprintjs/node-build-scripts | packages/demo-app/package.json:34 |  |
| workspace dev dependency | @blueprintjs/demo-app | @blueprintjs/stylelint-plugin | packages/demo-app/package.json:35 |  |
| workspace dev dependency | @blueprintjs/demo-app | @blueprintjs/webpack-build-scripts | packages/demo-app/package.json:36 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/colors | packages/docs-app/package.json:30 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/core | packages/docs-app/package.json:31 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/datetime | packages/docs-app/package.json:32 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/docs-data | packages/docs-app/package.json:33 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/docs-theme | packages/docs-app/package.json:34 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/icons | packages/docs-app/package.json:35 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/labs | packages/docs-app/package.json:36 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/select | packages/docs-app/package.json:37 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/table | packages/docs-app/package.json:38 |  |
| workspace dependency | @blueprintjs/docs-app | @blueprintjs/test-commons | packages/docs-app/package.json:39 |  |
| workspace dev dependency | @blueprintjs/docs-app | @blueprintjs/node-build-scripts | packages/docs-app/package.json:55 |  |
| workspace dev dependency | @blueprintjs/docs-app | @blueprintjs/stylelint-plugin | packages/docs-app/package.json:56 |  |
| workspace dev dependency | @blueprintjs/docs-app | @blueprintjs/webpack-build-scripts | packages/docs-app/package.json:57 |  |
| workspace dependency | @blueprintjs/docs-data | @blueprintjs/core | packages/docs-data/package.json:54 |  |
| workspace dependency | @blueprintjs/docs-data | @blueprintjs/docs-theme | packages/docs-data/package.json:55 |  |
| workspace dev dependency | @blueprintjs/docs-data | @blueprintjs/test-commons | packages/docs-data/package.json:63 |  |
| workspace dependency | @blueprintjs/docs-theme | @blueprintjs/colors | packages/docs-theme/package.json:35 |  |
| workspace dependency | @blueprintjs/docs-theme | @blueprintjs/core | packages/docs-theme/package.json:36 |  |
| workspace dependency | @blueprintjs/docs-theme | @blueprintjs/icons | packages/docs-theme/package.json:37 |  |
| workspace dependency | @blueprintjs/docs-theme | @blueprintjs/select | packages/docs-theme/package.json:38 |  |
| workspace dev dependency | @blueprintjs/docs-theme | @blueprintjs/node-build-scripts | packages/docs-theme/package.json:56 |  |
| workspace dev dependency | @blueprintjs/docs-theme | @blueprintjs/stylelint-plugin | packages/docs-theme/package.json:57 |  |
| workspace dependency | @blueprintjs/eslint-config | @blueprintjs/eslint-plugin | packages/eslint-config/package.json:6 |  |
| workspace dev dependency | @blueprintjs/eslint-plugin | @blueprintjs/node-build-scripts | packages/eslint-plugin/package.json:21 |  |
| workspace dev dependency | @blueprintjs/icons | @blueprintjs/node-build-scripts | packages/icons/package.json:65 |  |
| workspace dev dependency | @blueprintjs/icons | @blueprintjs/stylelint-plugin | packages/icons/package.json:66 |  |
| workspace dev dependency | @blueprintjs/icons | @blueprintjs/test-commons | packages/icons/package.json:67 |  |
| workspace dependency | @blueprintjs/labs | @blueprintjs/colors | packages/labs/package.json:30 |  |
| workspace dependency | @blueprintjs/labs | @blueprintjs/core | packages/labs/package.json:31 |  |
| workspace dev dependency | @blueprintjs/labs | @blueprintjs/node-build-scripts | packages/labs/package.json:46 |  |
| workspace dev dependency | @blueprintjs/labs | @blueprintjs/stylelint-plugin | packages/labs/package.json:47 |  |
| workspace dev dependency | @blueprintjs/labs | @blueprintjs/test-commons | packages/labs/package.json:48 |  |
| workspace dev dependency | @blueprintjs/labs | @blueprintjs/webpack-build-scripts | packages/labs/package.json:49 |  |
| workspace dependency | @blueprintjs/landing-app | @blueprintjs/colors | packages/landing-app/package.json:19 |  |
| workspace dependency | @blueprintjs/landing-app | @blueprintjs/core | packages/landing-app/package.json:20 |  |
| workspace dependency | @blueprintjs/landing-app | @blueprintjs/icons | packages/landing-app/package.json:21 |  |
| workspace dev dependency | @blueprintjs/landing-app | @blueprintjs/node-build-scripts | packages/landing-app/package.json:27 |  |
| workspace dev dependency | @blueprintjs/landing-app | @blueprintjs/stylelint-plugin | packages/landing-app/package.json:28 |  |
| workspace dev dependency | @blueprintjs/landing-app | @blueprintjs/webpack-build-scripts | packages/landing-app/package.json:29 |  |
| workspace dependency | @blueprintjs/select | @blueprintjs/colors | packages/select/package.json:40 |  |
| workspace dependency | @blueprintjs/select | @blueprintjs/core | packages/select/package.json:41 |  |
| workspace dependency | @blueprintjs/select | @blueprintjs/icons | packages/select/package.json:42 |  |
| workspace dev dependency | @blueprintjs/select | @blueprintjs/node-build-scripts | packages/select/package.json:57 |  |
| workspace dev dependency | @blueprintjs/select | @blueprintjs/stylelint-plugin | packages/select/package.json:58 |  |
| workspace dev dependency | @blueprintjs/select | @blueprintjs/test-commons | packages/select/package.json:59 |  |
| workspace dependency | @blueprintjs/stylelint-plugin | @blueprintjs/colors | packages/stylelint-plugin/package.json:14 |  |
| workspace dev dependency | @blueprintjs/stylelint-plugin | @blueprintjs/node-build-scripts | packages/stylelint-plugin/package.json:24 |  |
| workspace dev dependency | @blueprintjs/stylelint-plugin | @blueprintjs/stylelint-plugin | packages/stylelint-plugin/package.json:25 |  |
| workspace dependency | @blueprintjs/table-dev-app | @blueprintjs/colors | packages/table-dev-app/package.json:19 |  |
| workspace dependency | @blueprintjs/table-dev-app | @blueprintjs/core | packages/table-dev-app/package.json:20 |  |
| workspace dependency | @blueprintjs/table-dev-app | @blueprintjs/icons | packages/table-dev-app/package.json:21 |  |
| workspace dependency | @blueprintjs/table-dev-app | @blueprintjs/table | packages/table-dev-app/package.json:22 |  |
| workspace dev dependency | @blueprintjs/table-dev-app | @blueprintjs/node-build-scripts | packages/table-dev-app/package.json:29 |  |
| workspace dev dependency | @blueprintjs/table-dev-app | @blueprintjs/stylelint-plugin | packages/table-dev-app/package.json:30 |  |
| workspace dev dependency | @blueprintjs/table-dev-app | @blueprintjs/webpack-build-scripts | packages/table-dev-app/package.json:31 |  |
| workspace dependency | @blueprintjs/table | @blueprintjs/core | packages/table/package.json:40 |  |
| workspace dependency | @blueprintjs/table | @blueprintjs/icons | packages/table/package.json:41 |  |
| workspace dev dependency | @blueprintjs/table | @blueprintjs/colors | packages/table/package.json:57 |  |
| workspace dev dependency | @blueprintjs/table | @blueprintjs/node-build-scripts | packages/table/package.json:58 |  |
| workspace dev dependency | @blueprintjs/table | @blueprintjs/stylelint-plugin | packages/table/package.json:59 |  |
| workspace dev dependency | @blueprintjs/table | @blueprintjs/test-commons | packages/table/package.json:60 |  |
| workspace dev dependency | @blueprintjs/test-commons | @blueprintjs/node-build-scripts | packages/test-commons/package.json:61 |  |
| workspace dependency | @blueprintjs/webpack-build-scripts | @blueprintjs/node-build-scripts | packages/webpack-build-scripts/package.json:15 |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| npm | servizio o API | packages/docs-data/compile-docs-data.mts:148, scripts/circle-publish-npm:28 | npm | packages/docs-data/compile-docs-data.mts::fetchNpmPackageInfo, scripts/circle-publish-npm:26, scripts/circle-publish-npm:28 |
| CodeSandbox | servizio o API | packages/docs-theme/src/components/codeExample.tsx:96 | codesandbox | packages/docs-theme/src/components/codeExample.tsx::CodeSandboxButton |
| GitHub | servizio o API | packages/docs-app/src/components/docsIcon.tsx:34, .github/workflows/preview-comment.yml:90 | github | packages/docs-app/src/components/docsIcon.tsx::downloadIconFile, .github/workflows/preview-comment.yml:110, scripts/publish-npm-semver-tagged:6 |
| Github Pages | servizio o API | package.json:18, site/CNAME | github.pages | package.json:18 |
| CircleCI | servizio o API | .circleci/config.yml:1, .github/workflows/preview-comment.yml:41 | circleci | .github/workflows/preview-comment.yml:41, .github/workflows/preview-comment.yml:48, .github/workflows/preview-comment.yml:57, .github/workflows/preview-comment.yml:79 |
| Github Actions | servizio o API | .github/workflows/preview-comment.yml:7 | github.actions | .github/workflows/preview-comment.yml:16 |
| Chromatic | servizio o API | chromatic.config.json:2, .circleci/config.yml:236 | chromatic | .circleci/config.yml:236, package.json:39 |
| Policy bot | servizio o API | .circleci/config.yml:31, .policy.yml |  | .circleci/config.yml:31 |
| Autorelease | servizio o API | .palantir/autorelease.yml:12, .palantir/changelog.yml:1 |  | .palantir/autorelease.yml:12 |
| Dependabot | servizio o API | .github/dependabot.yml:7 | dependabot | .github/dependabot.yml:7 |

## 9. Entry points

### route

None.

### page

| module | template | route | title | rendered_by | note |
| --- | --- | --- | --- | --- | --- |
| @blueprintjs/docs-app | packages/docs-app/src/index.html | / | Blueprint – Documentation | packages/docs-app/src/index.tsx | a single page; the documentation pages are hash routes built from packages/docs-data/nav.json and the MDX files, served at /docs on the site |
| @blueprintjs/landing-app | packages/landing-app/src/index.html | / | Blueprint – A React-based UI toolkit for the web | packages/landing-app/src/index.tsx |  |
| @blueprintjs/demo-app | packages/demo-app/src/index.html | / | Blueprint – Demo App | packages/demo-app/src/index.tsx |  |
| @blueprintjs/table-dev-app | packages/table-dev-app/src/index.html | / | Blueprint Table - Home | packages/table-dev-app/src/index.tsx |  |
| @blueprintjs/table-dev-app | packages/table-dev-app/src/features.html | /features.html | Blueprint Table - Features (Legacy) | packages/table-dev-app/src/features.tsx |  |
| @blueprintjs/root | .storybook/main.ts | / | Storybook | .storybook/preview.tsx | stories of packages/{core,datetime,labs,select,table}/src/**/*.stories.tsx (56 files, all under core) and .storybook/tokens |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| @blueprintjs/docs-data | packages/docs-data/compile-docs-data.mts | packages/docs-data/compile-docs-data.mts:43 | tsx ./compile-docs-data.mts [all\|docs\|npm]; also the compile-docs-data launch configuration |
| @blueprintjs/core | packages/core/scripts/upgrade-blueprint-2.0.0-rename.sh | packages/core/package.json:22 | bin upgrade-blueprint-2.0.0-rename |
| @blueprintjs/core | packages/core/scripts/upgrade-blueprint-3.0.0-rename.sh | packages/core/package.json:23 | bin upgrade-blueprint-3.0.0-rename |
| @blueprintjs/core | packages/core/src/design-tokens/build.ts | packages/core/package.json:26 | build:tokens runs it with tsx before compile:css |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/assert-package-layout.mjs | packages/node-build-scripts/package.json:13 | bin assert-package-layout, run by dist:verify |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/css-dist.mjs | packages/node-build-scripts/package.json:14 | bin css-dist, run by dist:css |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/es-lint.mjs | packages/node-build-scripts/package.json:15 | bin es-lint, run by lint:es |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/generate-css-variables.mjs | packages/node-build-scripts/package.json:16 | bin generate-css-variables, run by dist:variables and compile:css-colors |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/sass-compile.mjs | packages/node-build-scripts/package.json:17 | bin sass-compile, run by compile:css |
| @blueprintjs/node-build-scripts | packages/node-build-scripts/sass-lint.mjs | packages/node-build-scripts/package.json:18 | bin sass-lint, run by lint:scss |
| @blueprintjs/icons | packages/icons/scripts/verify-icons.mjs | packages/icons/package.json:36 | icons:verify |
| @blueprintjs/icons | packages/icons/scripts/add-icons.mjs | packages/icons/package.json:34 | icons:add |
| @blueprintjs/icons | packages/icons/scripts/format-icons.mjs | packages/icons/package.json:35 | icons:format |
| @blueprintjs/icons | packages/icons/scripts/generate-icon-fonts.mjs | packages/icons/package.json:37 | first step of generate-icon-src |
| @blueprintjs/icons | packages/icons/scripts/generate-icon-paths.mjs | packages/icons/package.json:37 | second step of generate-icon-src |
| @blueprintjs/icons | packages/icons/scripts/generate-icon-components.mjs | packages/icons/package.json:37 | third step of generate-icon-src |
| @blueprintjs/icons | packages/icons/scripts/generate-next-icon-components.mjs | packages/icons/package.json:37 | fourth step of generate-icon-src |
| @blueprintjs/icons | packages/icons/scripts/generate-icon-name-map.mjs | packages/icons/package.json:37 | last step of generate-icon-src |
| @blueprintjs/root | scripts/pack-npm | .circleci/config.yml:256 | store-packages CI job |
| @blueprintjs/root | scripts/publish-npm-semver-tagged | .circleci/config.yml:269 | deploy-npm CI job |
| @blueprintjs/root | scripts/circle-publish-npm | scripts/publish-npm-semver-tagged:20 | called once per publishable package path |
| @blueprintjs/root | scripts/get-publishable-paths-from-semver-tags.mjs | scripts/publish-npm-semver-tagged:10 | node, prints the package paths tagged at HEAD |
| @blueprintjs/root | scripts/revert-lerna-publish | scripts/revert-lerna-publish:3 | run by hand after a botched lerna version; asks for confirmation |

### scheduled

| module | what | cron | at |
| --- | --- | --- | --- |
| @blueprintjs/root | weekly npm dependency update pull requests | weekly | .github/dependabot.yml:10 |

### event

| module | what | at |
| --- | --- | --- |
| @blueprintjs/root | every push runs the compile_lint_test_dist_deploy CircleCI workflow; deploy-npm only on develop, next and release/* | .circleci/config.yml:272 |
| @blueprintjs/root | a pipeline with run-chromatic runs the chromatic-on-demand workflow | .circleci/config.yml:315 |
| @blueprintjs/root | a commit status of ci/circleci: deploy-preview runs the Preview Comment workflow | .github/workflows/preview-comment.yml:7 |
| @blueprintjs/root | git commit runs lint-staged through the husky hook | .husky/pre-commit:1 |

### test

| module | runner | at | files | pattern | configured_in | note |
| --- | --- | --- | --- | --- | --- | --- |
| @blueprintjs/root | vitest | vitest.config.mts:13 | 0 | projects of ten package configurations | vitest.config.mts | a Vitest projects file over the packages' own configurations; no script of the root package.json runs it (pnpm test runs nx run-many -t test) |
| @blueprintjs/core | vitest | packages/core/vitest.config.mts:14 | 71 | src/**/*.test.{ts,tsx} | packages/core/vitest.config.mts | jsdom, setup from @blueprintjs/test-commons |
| @blueprintjs/core | vitest | packages/core/vitest.config.isotest.mts:12 | 1 | src/isotest.test.ts | packages/core/vitest.config.isotest.mts | isomorphic rendering in node |
| @blueprintjs/datetime | vitest | packages/datetime/vitest.config.mts:14 | 11 | src/**/*.test.{ts,tsx} | packages/datetime/vitest.config.mts |  |
| @blueprintjs/datetime | vitest | packages/datetime/vitest.config.isotest.mts:12 | 1 | src/isotest.test.ts | packages/datetime/vitest.config.isotest.mts |  |
| @blueprintjs/icons | vitest | packages/icons/vitest.config.mts:13 | 7 | src/**/*.test.{ts,tsx} | packages/icons/vitest.config.mts | needs src/generated |
| @blueprintjs/icons | vitest | packages/icons/vitest.config.isotest.mts:11 | 1 | src/isotest.test.ts | packages/icons/vitest.config.isotest.mts |  |
| @blueprintjs/select | vitest | packages/select/vitest.config.mts:14 | 9 | src/**/*.test.{ts,tsx} | packages/select/vitest.config.mts |  |
| @blueprintjs/select | vitest | packages/select/vitest.config.isotest.mts:12 | 1 | src/isotest.test.ts | packages/select/vitest.config.isotest.mts |  |
| @blueprintjs/table | vitest | packages/table/vitest.config.mts:14 | 33 | src/**/*.test.{ts,tsx} | packages/table/vitest.config.mts |  |
| @blueprintjs/table | vitest | packages/table/vitest.config.isotest.mts:12 | 1 | src/isotest.test.ts | packages/table/vitest.config.isotest.mts |  |
| @blueprintjs/labs | vitest | packages/labs/vitest.config.mts:15 | 3 | src/**/*.{test,spec}.{ts,tsx} | packages/labs/vitest.config.mts |  |
| @blueprintjs/docs-data | vitest | packages/docs-data/vitest.config.mts:11 | 3 | **/*.test.{ts,mts} | packages/docs-data/vitest.config.mts |  |
| @blueprintjs/eslint-plugin | vitest | packages/eslint-plugin/vitest.config.mts:11 | 10 | test/**/*.test.{ts,tsx} | packages/eslint-plugin/vitest.config.mts |  |
| @blueprintjs/stylelint-plugin | vitest | packages/stylelint-plugin/vitest.config.mts:10 | 6 | test/**/*.test.ts | packages/stylelint-plugin/vitest.config.mts |  |
| @blueprintjs/node-build-scripts | vitest | packages/node-build-scripts/vitest.config.mts:11 | 1 | src/**/*.test.ts | packages/node-build-scripts/vitest.config.mts |  |
| @blueprintjs/tslint-config | tslint --test | packages/tslint-config/package.json:9 | 7 | test/rules/**/tslint.json | packages/tslint-config/package.json |  |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| npm | registry metadata of each library with all versions and dist-tags | packages/docs-data/compile-docs-data.mts:148 |
| npm | pnpm publish with the next tag from the next branch | scripts/circle-publish-npm:26 |
| npm | pnpm publish --access public | scripts/circle-publish-npm:28 |
| CodeSandbox | form POST /api/v1/sandboxes/define with the compressed example files | packages/docs-theme/src/components/codeExample.tsx:96 |
| GitHub | download of a raw icon SVG from raw.githubusercontent.com | packages/docs-app/src/components/docsIcon.tsx:36 |
| GitHub | git fetch --tags | scripts/publish-npm-semver-tagged:6 |
| GitHub | GET the open pull requests of the commit | .github/workflows/preview-comment.yml:90 |
| GitHub | GET the issue comments to find the previous preview comment | .github/workflows/preview-comment.yml:106 |
| GitHub | PATCH the previous preview comment | .github/workflows/preview-comment.yml:108 |
| GitHub | POST a new preview comment | .github/workflows/preview-comment.yml:110 |
| CircleCI | GET /api/v2/workflow/{id} | .github/workflows/preview-comment.yml:41 |
| CircleCI | GET /api/v2/workflow/{id}/job | .github/workflows/preview-comment.yml:48 |
| CircleCI | GET /api/v2/pipeline/{id} | .github/workflows/preview-comment.yml:57 |
| CircleCI | HEAD-like GET of each preview artifact on output.circle-artifacts.com | .github/workflows/preview-comment.yml:79 |
| Policy bot | PUT /api/validate with .policy.yml | .circleci/config.yml:31 |
| Chromatic | chromatic CLI upload of storybook-static | .circleci/config.yml:236 |
| Github Pages | gh-pages pushes site/ to the gh-pages branch | package.json:18 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| localStorage/blueprint-docs-theme | browser local storage key | packages/docs-app/src/components/blueprintDocs.tsx:43 | entità | packages/docs-app/src/components/blueprintDocs.tsx:58 | packages/docs-app/src/components/blueprintDocs.tsx:53 |
| sessionStorage/BP_TABLE_MUTABLE_TABLE_DEV_PREVIEW | browser session storage key holding JSON | packages/table-dev-app/src/mutableTable.tsx:346 | entità | packages/table-dev-app/src/localStore.ts:62 | packages/table-dev-app/src/localStore.ts:50 |
| fs/packages/docs-data/src/generated | git-ignored JSON and CommonJS files | packages/docs-data/compile-docs-data.mts:40 | filesystem | packages/docs-data/compile-docs-data.mts:110, packages/docs-data/compile-docs-data.mts:119, packages/docs-data/compile-docs-data.mts:195 | packages/docs-data/src/index.js:10, packages/docs-data/src/index.js:11, packages/docs-data/src/index.js:12 |
| fs/packages/icons/src/generated | git-ignored generated TypeScript, fonts and Sass | packages/icons/scripts/common.mjs:62 | filesystem | packages/icons/scripts/common.mjs:130, packages/icons/scripts/generate-icon-fonts.mjs:58 | packages/icons/src/allPaths.ts:19, packages/icons/src/iconNames.ts:22, packages/icons/src/iconNameConversion.ts:17 |
| fs/packages/core/src/design-tokens/build | git-ignored Sass token files | packages/core/src/design-tokens/sd.config.ts:986 | filesystem | packages/core/src/design-tokens/sd.config.ts:1015 | packages/core/src/blueprint.scss:9, packages/core/src/blueprint-design-tokens.scss:6 |
| fs/packages/*/lib | git-ignored compiled JavaScript, CSS and Sass variables of the libraries | nx.json:5, .gitignore:30 | filesystem | packages/node-build-scripts/src/sass/sassCompileFile.mjs:32, packages/node-build-scripts/generate-css-variables.mjs:38 | packages/core/src/blueprint.scss:11, .storybook/preview.tsx:23 |
| fs/packages/*/dist | git-ignored webpack bundles of the apps | nx.json:76, .gitignore:29 | filesystem | packages/docs-app/webpack.config.mjs:60, packages/landing-app/webpack.config.mjs:48, packages/demo-app/webpack.config.mjs:34, packages/table-dev-app/webpack.config.mjs:35 | package.json:15, package.json:16 |
| fs/site | staging folder of the GitHub Pages site | package.json:15, .gitignore:40 | filesystem | package.json:14, package.json:15, package.json:16, package.json:17 | package.json:18, package.json:32 |

## 13. Configuration

| declared_in | key | reads | default | note |
| --- | --- | --- | --- | --- |
| packages/webpack-build-scripts/webpack.config.base.mjs:37 | PORT | packages/webpack-build-scripts/webpack.config.base.mjs:143 | 9001 | demo-app sets PORT=9002 in its dev script |
| packages/webpack-build-scripts/webpack.config.base.mjs:36 | NODE_ENV | packages/webpack-build-scripts/webpack.config.base.mjs:36, packages/icons/src/next/iconLoaderNext.ts:136 |  | production minifies and extracts CSS; the apps' dist scripts set it |
| packages/node-build-scripts/src/utils.mjs:28 | JUNIT_REPORT_PATH | packages/node-build-scripts/src/utils.mjs:38 |  | set to reports in CircleCI jobs: lint and test reports become JUnit XML |
| packages/icons/scripts/cliLogger.mjs:28 | NO_COLOR | packages/icons/scripts/cliLogger.mjs:28 |  |  |
| packages/icons/scripts/cliLogger.mjs:31 | FORCE_COLOR | packages/icons/scripts/cliLogger.mjs:31 |  |  |
| scripts/circle-publish-npm:6 | CIRCLECI | scripts/circle-publish-npm:6 |  |  |
| scripts/circle-publish-npm:13 | CIRCLE_BRANCH | scripts/circle-publish-npm:13 |  |  |
| scripts/circle-publish-npm:14 | CIRCLE_TAG | scripts/circle-publish-npm:14 |  |  |
| .circleci/config.yml:192 | CIRCLE_NODE_INDEX | .circleci/config.yml:153, .circleci/config.yml:192 |  |  |
| .circleci/config.yml:232 | CHROMATIC_PROJECT_TOKEN | .circleci/config.yml:232 |  | a secret of the CircleCI project; the job exits early without it |
| .circleci/config.yml:268 | NPM_ID_TOKEN | .circleci/config.yml:268 |  | an OIDC token for npm trusted publishing, minted by the CircleCI job |
| .github/workflows/preview-comment.yml:22 | GH_TOKEN | .github/workflows/preview-comment.yml:90 |  | the workflow's github.token |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | before | needs | note | in_daodan | targets | shell | env | whole_system | runner | scope | surface | interactive | also_in | ports | port | port_in | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | @blueprintjs/root |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .circleci/config.yml:42 | pnpm install --frozen-lockfile | Installs every workspace member from pnpm-lock.yaml; the root prepare script then installs the husky hook. | `[{"root": ".", "argv": ["sudo", "corepack", "enable"], "declared_in": ".circleci/config.yml:41"}]` | `{"tools": [{"name": "node 24.14.1 (cimg/node image)", "at": ".circleci/config.yml:10"}, {"name": "pnpm 12.21.0 through corepack", "at": "package.json:6"}]}` | the checkout-code job; every later job attaches its node_modules | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/root |  |  | . | husky | project | dichiarato | package.json:40 | "prepare": "husky" | Installs the git pre-commit hook; runs by itself after pnpm install. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/root |  |  | . | nx, compile, @blueprintjs/docs-data | project | dichiarato | package.json:27 | "docs-data": "nx compile @blueprintjs/docs-data" | Generates the documentation data (docs.json, nav constants, npm version data) the docs app imports. |  |  |  | not measured | @blueprintjs/docs-data, @blueprintjs/docs-app |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/docs-data |  |  | packages/docs-data | pnpm, nx, compile, @blueprintjs/docs-data, --excludeTaskDependencies | ci | dichiarato | .circleci/config.yml:83 | pnpm nx compile @blueprintjs/docs-data --excludeTaskDependencies | Compiles the docs data in the compile-docs CI job, uncached, from the libraries compiled earlier. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}, {"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` | `{"services": [{"name": "the npm registry (falls back to local versions on failure)", "at": "packages/docs-data/compile-docs-data.mts:184"}]}` | runs from the repository root in CI; root is the module it compiles | not measured | @blueprintjs/docs-app |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/docs-data |  |  | packages/docs-data | tsx, ./compile-docs-data.mts | project | dichiarato | packages/docs-data/package.json:9 | "compile": "tsx ./compile-docs-data.mts" | Runs documentalist over the libraries and writes src/generated/docs.json, nav-constants.js and npm-data.json. |  | `{"commands": [{"name": "pnpm compile of the libraries (nx dependsOn ^compile)", "at": "packages/docs-data/package.json:35"}], "services": [{"name": "the npm registry (falls back to local versions on failure)", "at": "packages/docs-data/compile-docs-data.mts:184"}]}` |  | not measured | @blueprintjs/docs-app |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/docs-data |  |  | packages/docs-data | tsx, ./compile-docs-data.mts, docs | project | dichiarato | packages/docs-data/package.json:10 | "compile:docs": "tsx ./compile-docs-data.mts docs" | Regenerates only docs.json and nav-constants.js, without the npm request. |  |  |  | not measured | @blueprintjs/docs-app |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/docs-data |  |  | packages/docs-data | tsx, ./compile-docs-data.mts, npm | project | dichiarato | packages/docs-data/package.json:11 | "compile:npm-data": "tsx ./compile-docs-data.mts npm" | Regenerates only npm-data.json from the npm registry. |  |  |  | not measured | @blueprintjs/docs-app |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/icons |  |  | packages/icons | node scripts/generate-icon-fonts.mjs && node scripts/generate-icon-paths.mjs && node scripts/generate-icon-components.mjs && node scripts/generate-next-icon-components.mjs && node scripts/generate-icon-name-map.mjs | project | dichiarato | packages/icons/package.json:37 | "generate-icon-src": "node scripts/generate-icon-fonts.mjs | Generates the icon fonts, path modules, React components and name map into src/generated from resources/icons. |  |  | the first step of the icons compile script | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/icons |  |  | . | pnpm, --filter, @blueprintjs/icons, generate-icon-src | ci | dichiarato | .circleci/config.yml:171 | pnpm --filter @blueprintjs/icons generate-icon-src | Generates the icon sources in the type-check-icons CI job. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}, {"root": ".", "argv": ["pnpm", "nx", "compile", "@blueprintjs/test-commons"], "declared_in": ".circleci/config.yml:169"}, {"root": ".", "argv": ["pnpm", "--filter", "@blueprintjs/icons", "icons:verify"], "declared_in": ".circleci/config.yml:170"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @blueprintjs/core |  |  | packages/core | tsx, src/design-tokens/build.ts | project | dichiarato | packages/core/package.json:26 | "build:tokens": "tsx src/design-tokens/build.ts" | Builds the design token Sass files into src/design-tokens/build with Style Dictionary; compile:css runs it first. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root |  |  | . | pnpm, compile, --parallel=7, --exclude, @blueprintjs/docs-data | ci | dichiarato | .circleci/config.yml:66 | pnpm compile --parallel=7 --exclude @blueprintjs/docs-data | Compiles every package except docs-data through Nx in the compile CI job. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root |  |  | . | nx, run-many, -t, compile | project | dichiarato | package.json:12 | "compile": "nx run-many -t compile" | Compiles every package's compile target (TypeScript to lib/esm, lib/cjs, lib/esnext and Sass to lib/css) in dependency order. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root |  |  | . | pnpm, dist, --parallel=7 | ci | dichiarato | .circleci/config.yml:132 | pnpm dist --parallel=7 | Runs every dist target: CSS distribution and layout checks of the libraries, production bundles of the apps. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}, {"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}, {"root": ".", "argv": ["pnpm", "nx", "compile", "@blueprintjs/docs-data", "--excludeTaskDependencies"], "declared_in": ".circleci/config.yml:83"}]` |  | NODE_ENV is set by the job's environment at .circleci/config.yml:127 | not measured |  |  | `{"NODE_ENV": "test"}` |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root |  |  | . | nx, run-many, -t, dist | project | dichiarato | package.json:26 | "dist": "nx run-many -t dist" | Runs every package's dist target. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root |  |  | . | nx, run-many, -t, bundle | project | dichiarato | package.json:11 | "bundle": "nx run-many -t bundle" | Builds the webpack bundles of the four apps. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root | Storybook |  | . | pnpm, build-storybook | ci | dichiarato | .circleci/config.yml:136 | pnpm build-storybook | Builds the static Storybook into storybook-static in the dist CI job. | `[{"root": ".", "argv": ["pnpm", "dist", "--parallel=7"], "declared_in": ".circleci/config.yml:132"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/root | Storybook |  | . | storybook, build, --stats-json | project | dichiarato | package.json:38 | "build-storybook": "storybook build --stats-json" | Builds the static Storybook with its stats file. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/test-commons |  |  | . | pnpm, nx, compile, @blueprintjs/test-commons | ci | dichiarato | .circleci/config.yml:169 | pnpm nx compile @blueprintjs/test-commons | Compiles the test helpers before the icons type check in CI. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/colors |  |  | packages/colors | run-p, compile:* | project | dichiarato | packages/colors/package.json:15 | "compile": "run-p | Runs compile:esm, compile:cjs, compile:esnext (tsc), compile:css (sass-compile) and compile:css-colors (generate-css-variables). |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/colors |  |  | packages/colors | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/colors/package.json:21 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/core |  |  | packages/core | run-p, compile:* | project | dichiarato | packages/core/package.json:29 | "compile": "run-p | Runs compile:esm, compile:cjs, compile:esnext (tsc -p ./src/tsconfig.build.json) and compile:css (build:tokens, then sass-compile). |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/core |  |  | packages/core | run-s, dist:* | project | dichiarato | packages/core/package.json:35 | "dist": "run-s | Runs dist:css (css-dist), dist:variables (generate-css-variables) and dist:verify (assert-package-layout). |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/core |  |  | packages/core | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/core/package.json:34 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/core |  |  | packages/core | sass-compile, ./src | project | dichiarato | packages/core/package.json:27 | "build:sass": "sass-compile ./src" | Compiles the core Sass into lib/css without building the design tokens first. |  |  | no other script calls it; compile:css runs the same sass-compile after build:tokens | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime |  |  | packages/datetime | run-p, compile:* | project | dichiarato | packages/datetime/package.json:19 | "compile": "run-p | Compiles the TypeScript outputs and the CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime |  |  | packages/datetime | run-s, dist:* | project | dichiarato | packages/datetime/package.json:25 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime |  |  | packages/datetime | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/datetime/package.json:24 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime2 |  |  | packages/datetime2 | run-p, compile:* | project | dichiarato | packages/datetime2/package.json:19 | "compile": "run-p | Compiles the re-exports and the CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime2 |  |  | packages/datetime2 | run-s, dist:* | project | dichiarato | packages/datetime2/package.json:25 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/datetime2 |  |  | packages/datetime2 | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/datetime2/package.json:24 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/docs-theme |  |  | packages/docs-theme | run-p, compile:* | project | dichiarato | packages/docs-theme/package.json:19 | "compile": "run-p | Compiles the docs theme TypeScript outputs and its CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/docs-theme |  |  | packages/docs-theme | run-s, dist:* | project | dichiarato | packages/docs-theme/package.json:25 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/docs-theme |  |  | packages/docs-theme | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/docs-theme/package.json:24 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/icons |  |  | packages/icons | npm-run-all, -s, icons:verify, generate-icon-src, -p, compile:*, -p, copy:* | project | dichiarato | packages/icons/package.json:23 | "compile": "npm-run-all -s | Verifies the SVGs, generates the icon sources, compiles TypeScript and Sass, and copies the Sass variables and fonts into lib. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/icons |  |  | packages/icons | run-s, dist:* | project | dichiarato | packages/icons/package.json:31 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/icons |  |  | packages/icons | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/icons/package.json:30 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/labs |  |  | packages/labs | run-p, compile:* | project | dichiarato | packages/labs/package.json:12 | "compile": "run-p | Compiles the labs TypeScript outputs and CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/labs |  |  | packages/labs | run-s, dist:* | project | dichiarato | packages/labs/package.json:18 | "dist": "run-s | Runs css-dist. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/labs |  |  | packages/labs | pnpm, dev | project | dichiarato | packages/labs/package.json:24 | "start": "pnpm dev" | The start script: runs the dev watcher (compile:esm and compile:css with --watch); does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/labs |  |  | packages/labs | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/labs/package.json:17 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/select |  |  | packages/select | run-p, compile:* | project | dichiarato | packages/select/package.json:19 | "compile": "run-p | Compiles the select TypeScript outputs and CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/select |  |  | packages/select | run-s, dist:* | project | dichiarato | packages/select/package.json:25 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/select |  |  | packages/select | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/select/package.json:24 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/table |  |  | packages/table | run-p, compile:* | project | dichiarato | packages/table/package.json:19 | "compile": "run-p | Compiles the table TypeScript outputs and CSS. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/table |  |  | packages/table | run-s, dist:* | project | dichiarato | packages/table/package.json:25 | "dist": "run-s | Runs css-dist and assert-package-layout. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/table |  |  | packages/table | run-p, compile:esm --watch, compile:css --watch | project | dichiarato | packages/table/package.json:24 | "dev": "run-p | Recompiles the ESM output and the CSS on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/eslint-plugin |  |  | packages/eslint-plugin | tsc, -p, src/ | project | dichiarato | packages/eslint-plugin/package.json:8 | "compile": "tsc -p src/" | Compiles the ESLint rules into lib. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/stylelint-plugin |  |  | packages/stylelint-plugin | tsc, -p, src/ | project | dichiarato | packages/stylelint-plugin/package.json:8 | "compile": "tsc -p src/" | Compiles the Stylelint rules into lib. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/tslint-config |  |  | packages/tslint-config | tsc, -p, ./src | project | dichiarato | packages/tslint-config/package.json:8 | "compile": "tsc -p ./src" | Compiles the TSLint rules into lib. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/test-commons |  |  | packages/test-commons | tsc, -p, ./src | project | dichiarato | packages/test-commons/package.json:36 | "compile": "tsc -p ./src" | Compiles the test helpers into lib. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/test-commons |  |  | packages/test-commons | pnpm, compile, --watch | project | dichiarato | packages/test-commons/package.json:38 | "dev": "pnpm compile --watch" | Recompiles the test helpers on every change; does not end. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/docs-app | Documentation site |  | packages/docs-app | webpack | project | dichiarato | packages/docs-app/package.json:7 | "bundle": "webpack" | Bundles the documentation site into dist. |  | `{"commands": [{"name": "pnpm compile and pnpm docs-data", "at": "packages/docs-data/src/index.js:10"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/docs-app | Documentation site |  | packages/docs-app | pnpm, bundle | project | dichiarato | packages/docs-app/package.json:11 | "dist": "NODE_ENV=production pnpm bundle" | Production bundle of the documentation site. |  |  |  | not measured |  |  | `{"NODE_ENV": "production"}` |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/landing-app | Landing page |  | packages/landing-app | webpack | project | dichiarato | packages/landing-app/package.json:7 | "bundle": "webpack" | Bundles the landing page into dist. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/landing-app | Landing page |  | packages/landing-app | pnpm, bundle | project | dichiarato | packages/landing-app/package.json:10 | "dist": "NODE_ENV=production pnpm bundle" | Production bundle of the landing page. |  |  |  | not measured |  |  | `{"NODE_ENV": "production"}` |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/demo-app | Demo app |  | packages/demo-app | webpack | project | dichiarato | packages/demo-app/package.json:7 | "bundle": "webpack" | Bundles the demo app into dist. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/demo-app | Demo app |  | packages/demo-app | pnpm, bundle | project | dichiarato | packages/demo-app/package.json:11 | "dist": "NODE_ENV=production pnpm bundle" | Production bundle of the demo app. |  |  |  | not measured |  |  | `{"NODE_ENV": "production"}` |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/table-dev-app | Table dev app |  | packages/table-dev-app | webpack | project | dichiarato | packages/table-dev-app/package.json:7 | "bundle": "webpack" | Bundles the two table dev pages into dist. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @blueprintjs/table-dev-app | Table dev app |  | packages/table-dev-app | pnpm, bundle | project | dichiarato | packages/table-dev-app/package.json:10 | "dist": "NODE_ENV=production pnpm bundle" | Production bundle of the table dev app. |  |  |  | not measured |  |  | `{"NODE_ENV": "production"}` |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | nx, run-many, -t, test | project | dichiarato | package.json:35 | "test": "nx run-many -t test" | Runs every package's test script after compiling their dependencies (Vitest in most, tslint --test in tslint-config, exit 0 in seven). |  |  |  | not measured |  |  |  | yes | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/root |  |  | . | vitest, run | project | dichiarato | vitest.config.mts:13 | projects: [ | Runs the ten package Vitest projects from the root configuration. |  |  | the runner's own command for vitest.config.mts; no script of the root package.json calls it | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/root |  |  | . | pnpm, nx, run-many, -t, test:iso | ci | dichiarato | .circleci/config.yml:219 | pnpm nx run-many -t test:iso | Runs the isomorphic rendering tests of core, datetime, icons, select and table in node. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}, {"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/core |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/core | ci | dichiarato | .circleci/config.yml:194 | pnpm nx test:vitest:run @blueprintjs/core | Shard 1 of test-react-18: the core component tests in jsdom. | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".circleci/config.yml:42"}, {"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` | `{"env": [{"name": "CIRCLE_NODE_INDEX", "at": ".circleci/config.yml:192"}]}` |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/datetime |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/datetime | ci | dichiarato | .circleci/config.yml:195 | pnpm nx test:vitest:run @blueprintjs/datetime | Shard 2 of test-react-18: datetime tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/icons |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/icons, --reporter=default, --reporter=junit, --outputFile=../../reports/icons.xml | ci | dichiarato | .circleci/config.yml:197 | pnpm nx test:vitest:run @blueprintjs/icons | Shard 3 of test-react-18: icons tests with a JUnit report. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/labs |  |  | . | pnpm, nx, test, @blueprintjs/labs, --excludeTaskDependencies, --reporter=default, --reporter=junit, --outputFile=../../reports/labs.xml | ci | dichiarato | .circleci/config.yml:199 | pnpm nx test @blueprintjs/labs --excludeTaskDependencies | Shard 3 of test-react-18, after icons: labs tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/select |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/select | ci | dichiarato | .circleci/config.yml:202 | pnpm nx test:vitest:run @blueprintjs/select | Shard 4 of test-react-18: select tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/table |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/table | ci | dichiarato | .circleci/config.yml:203 | pnpm nx test:vitest:run @blueprintjs/table | Shard 5 of test-react-18: table tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/eslint-plugin |  |  | . | pnpm, nx, test, @blueprintjs/eslint-plugin | ci | dichiarato | .circleci/config.yml:154 | pnpm nx test @blueprintjs/eslint-plugin | Shard 0 of test-node-libs: the ESLint rule tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/stylelint-plugin |  |  | . | pnpm, nx, test, @blueprintjs/stylelint-plugin | ci | dichiarato | .circleci/config.yml:155 | pnpm nx test @blueprintjs/stylelint-plugin | Shard 1 of test-node-libs: the Stylelint rule tests. | `[{"root": ".", "argv": ["pnpm", "compile", "--parallel=7", "--exclude", "@blueprintjs/docs-data"], "declared_in": ".circleci/config.yml:66"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/docs-data |  |  | . | pnpm, nx, test:vitest:run, @blueprintjs/docs-data, --reporter=default, --reporter=junit, --outputFile=../../reports/docs-data.xml | ci | dichiarato | .circleci/config.yml:86 | pnpm nx test:vitest:run @blueprintjs/docs-data | The docs data tests in the compile-docs CI job, with a JUnit report. | `[{"root": ".", "argv": ["pnpm", "nx", "compile", "@blueprintjs/docs-data", "--excludeTaskDependencies"], "declared_in": ".circleci/config.yml:83"}]` |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/root | Storybook |  | . | pnpm, exec, chromatic, --storybook-build-dir, storybook-static, --exit-zero-on-changes, --only-changed, --trace-changed | ci | dichiarato | .circleci/config.yml:236 | pnpm exec chromatic --storybook-build-dir storybook-static | Uploads the built Storybook to Chromatic and compares the changed stories with the baselines; only on develop or on demand. | `[{"root": ".", "argv": ["pnpm", "build-storybook"], "declared_in": ".circleci/config.yml:136"}]` | `{"env": [{"name": "CHROMATIC_PROJECT_TOKEN", "at": ".circleci/config.yml:232"}], "services": [{"name": "Chromatic", "at": "chromatic.config.json:2"}]}` | the job exits 0 without uploading when the token is not set | not measured |  |  |  |  | chromatic | ui | web |  |  |  |  |  |  |
| tests | @blueprintjs/root | Storybook |  | . | chromatic | project | dichiarato | package.json:39 | "chromatic": "chromatic" | Runs the Chromatic CLI, which builds Storybook with build-storybook (chromatic.config.json) and uploads it. |  | `{"env": [{"name": "CHROMATIC_PROJECT_TOKEN", "at": ".circleci/config.yml:232"}]}` |  | not measured |  |  |  |  | chromatic | ui | web |  |  |  |  |  |  |
| tests | @blueprintjs/core |  |  | packages/core | run-s, test:typeCheck, test:iso, test:vitest:run | project | dichiarato | packages/core/package.json:44 | "test": "run-s test:typeCheck test:iso test:vitest:run" | Type-checks the tests, then runs the isomorphic tests and the jsdom tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/core |  | packages/core/package.json:44 | packages/core | vitest, run, --config, vitest.config.isotest.mts | project | dichiarato | packages/core/package.json:45 | "test:iso": "vitest run --config vitest.config.isotest.mts" | Renders every component in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/core |  | packages/core/package.json:44 | packages/core | vitest, run | project | dichiarato | packages/core/package.json:48 | "test:vitest:run": "vitest run" | Runs the 71 component tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/core |  |  | packages/core | vitest | project | dichiarato | packages/core/package.json:47 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/datetime |  |  | packages/datetime | run-s, test:typeCheck, test:iso, test:vitest:run | project | dichiarato | packages/datetime/package.json:32 | "test": "run-s test:typeCheck test:iso test:vitest:run" | Type-checks the tests, then runs the isomorphic and jsdom tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/datetime |  | packages/datetime/package.json:32 | packages/datetime | vitest, run, --config, vitest.config.isotest.mts | project | dichiarato | packages/datetime/package.json:34 | "test:iso": "vitest run --config vitest.config.isotest.mts" | Renders every datetime component in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/datetime |  | packages/datetime/package.json:32 | packages/datetime | vitest, run | project | dichiarato | packages/datetime/package.json:36 | "test:vitest:run": "vitest run" | Runs the datetime tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/datetime |  |  | packages/datetime | vitest | project | dichiarato | packages/datetime/package.json:35 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/icons |  |  | packages/icons | run-s, test:typeCheck, test:iso, test:vitest:run | project | dichiarato | packages/icons/package.json:42 | "test": "run-s test:typeCheck test:iso test:vitest:run" | Type-checks the tests, then runs the isomorphic and jsdom tests. |  | `{"commands": [{"name": "generate-icon-src (the tests import src/generated)", "at": "packages/icons/src/allPaths.ts:19"}]}` |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/icons |  | packages/icons/package.json:42 | packages/icons | vitest, run, --config, vitest.config.isotest.mts | project | dichiarato | packages/icons/package.json:44 | "test:iso": "vitest run --config vitest.config.isotest.mts" | Imports the generated icon modules in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/icons |  | packages/icons/package.json:42 | packages/icons | vitest, run | project | dichiarato | packages/icons/package.json:46 | "test:vitest:run": "vitest run" | Runs the icons tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/icons |  |  | packages/icons | vitest | project | dichiarato | packages/icons/package.json:45 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/select |  |  | packages/select | run-s, test:typeCheck, test:iso, test:vitest:run | project | dichiarato | packages/select/package.json:32 | "test": "run-s test:typeCheck test:iso test:vitest:run" | Type-checks the tests, then runs the isomorphic and jsdom tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/select |  | packages/select/package.json:32 | packages/select | vitest, run, --config, vitest.config.isotest.mts | project | dichiarato | packages/select/package.json:34 | "test:iso": "vitest run --config vitest.config.isotest.mts" | Renders every select component in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/select |  | packages/select/package.json:32 | packages/select | vitest, run | project | dichiarato | packages/select/package.json:36 | "test:vitest:run": "vitest run" | Runs the select tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/select |  |  | packages/select | vitest | project | dichiarato | packages/select/package.json:35 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/table |  |  | packages/table | run-s, test:typeCheck, test:iso, test:vitest:run | project | dichiarato | packages/table/package.json:32 | "test": "run-s test:typeCheck test:iso test:vitest:run" | Type-checks the tests, then runs the isomorphic and jsdom tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/table |  | packages/table/package.json:32 | packages/table | vitest, run, --config, vitest.config.isotest.mts | project | dichiarato | packages/table/package.json:34 | "test:iso": "vitest run --config vitest.config.isotest.mts" | Renders the table in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/table |  | packages/table/package.json:32 | packages/table | vitest, run | project | dichiarato | packages/table/package.json:36 | "test:vitest:run": "vitest run" | Runs the 33 table tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/table |  |  | packages/table | vitest | project | dichiarato | packages/table/package.json:35 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/labs |  |  | packages/labs | vitest, run | project | dichiarato | packages/labs/package.json:25 | "test": "vitest run" | Runs the labs tests in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/labs |  |  | packages/labs | vitest, watch | project | dichiarato | packages/labs/package.json:26 | "test:watch": "vitest watch" | Runs the labs tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/docs-data |  |  | packages/docs-data | vitest, run | project | dichiarato | packages/docs-data/package.json:12 | "test": "vitest run" | Runs the compiler, navigation helper and navigation route tests in node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  | packages/docs-data/package.json:14 |  |  |  |  |
| tests | @blueprintjs/docs-data |  |  | packages/docs-data | vitest | project | dichiarato | packages/docs-data/package.json:13 | "test:vitest": "vitest" | Runs the tests in watch mode. |  |  |  | not measured |  |  |  |  | vitest | unit |  | yes |  |  |  |  |  |
| tests | @blueprintjs/eslint-plugin |  |  | packages/eslint-plugin | vitest, run | project | dichiarato | packages/eslint-plugin/package.json:11 | "test": "vitest run" | Runs the ESLint rule tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/stylelint-plugin |  |  | packages/stylelint-plugin | vitest, run | project | dichiarato | packages/stylelint-plugin/package.json:11 | "test": "vitest run" | Runs the Stylelint rule tests. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/node-build-scripts |  |  | packages/node-build-scripts | vitest, run | project | dichiarato | packages/node-build-scripts/package.json:10 | "test": "vitest run" | Runs the CSS variables generator test. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |
| tests | @blueprintjs/tslint-config |  |  | packages/tslint-config | tslint, --rules-dir, ./lib/rules, --test, test/rules/**/tslint.json | project | dichiarato | packages/tslint-config/package.json:9 | tslint --rules-dir ./lib/rules --test test/rules/**/tslint.json | Runs the TSLint rule fixtures against the compiled rules. |  | `{"commands": [{"name": "tsc -p ./src (the rules are read from lib)", "at": "packages/tslint-config/package.json:8"}]}` |  | not measured |  |  |  |  | tslint | unit |  |  |  |  |  |  |  |
| starts |  | Documentation site |  | . | nx, run-many, -t, dev, --exclude, @blueprintjs/landing-app, @blueprintjs/table-dev-app | project | dichiarato | package.json:19 | "dev": "nx run-many -t dev --exclude @blueprintjs/landing-app @blueprintjs/table-dev-app" | Compiles the libraries, then runs every library's watcher with the docs and demo dev servers. |  |  | Nx runs ^compile and ^dist:variables first (nx.json:19); the docs app also needs the docs data | not measured |  |  |  | yes |  |  | web |  |  | `[{"service": "@blueprintjs/docs-app", "port": 9001, "port_in": "packages/webpack-build-scripts/webpack.config.base.mjs:37"}, {"service": "@blueprintjs/demo-app", "port": 9002, "port_in": "packages/demo-app/package.json:10"}]` |  |  |  |
| starts | @blueprintjs/root | Documentation site |  | . | nx, run-many, -t, dev, -p, @blueprintjs/core, @blueprintjs/icons, @blueprintjs/docs-app | project | dichiarato | package.json:20 | "dev:core" | Watches core and icons and serves the docs app. |  |  |  | not measured | @blueprintjs/core, @blueprintjs/icons, @blueprintjs/docs-app |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Documentation site |  | . | nx, run-many, -t, dev, -p, @blueprintjs/docs-app, @blueprintjs/docs-theme | project | dichiarato | package.json:21 | "dev:docs" | Watches the docs theme and serves the docs app. |  |  |  | not measured | @blueprintjs/docs-app, @blueprintjs/docs-theme |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Documentation site |  | . | nx, run-many, -t, dev, -p, @blueprintjs/datetime, @blueprintjs/datetime2, @blueprintjs/docs-app | project | dichiarato | package.json:22 | "dev:datetime" | Watches datetime and datetime2 and serves the docs app. |  |  |  | not measured | @blueprintjs/datetime, @blueprintjs/datetime2, @blueprintjs/docs-app |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Documentation site |  | . | nx, run-many, -t, dev, -p, @blueprintjs/select, @blueprintjs/docs-app | project | dichiarato | package.json:23 | "dev:select" | Watches select and serves the docs app. |  |  |  | not measured | @blueprintjs/select, @blueprintjs/docs-app |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Table dev app |  | . | nx, run-many, -t, dev, -p, @blueprintjs/table, @blueprintjs/table-dev-app | project | dichiarato | package.json:24 | "dev:table" | Watches table and serves the table dev app. |  |  |  | not measured | @blueprintjs/table, @blueprintjs/table-dev-app |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Demo app |  | . | nx, run, @blueprintjs/demo-app:dev | project | dichiarato | package.json:25 | "dev:demo": "nx run @blueprintjs/demo-app:dev" | Compiles the libraries and serves the demo app. |  |  |  | not measured | @blueprintjs/demo-app |  |  |  |  |  | web |  |  |  | 9002 | packages/demo-app/package.json:10 |  |
| starts | @blueprintjs/docs-app | Documentation site |  | packages/docs-app | webpack-dev-server | project | dichiarato | packages/docs-app/package.json:10 | "dev": "webpack-dev-server" | Serves the documentation site with hot reload on 0.0.0.0. |  | `{"commands": [{"name": "pnpm compile (the libraries' lib folders)", "at": "nx.json:19"}, {"name": "pnpm docs-data (src/generated of docs-data)", "at": "packages/docs-data/src/index.js:10"}], "env": [{"name": "PORT", "at": "packages/webpack-build-scripts/webpack.config.base.mjs:37"}]}` | packages/docs-app/README.md:12 says 9001; CONTRIBUTING.md:40 says 9000 | not measured |  |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/demo-app | Demo app |  | packages/demo-app | webpack-dev-server | project | dichiarato | packages/demo-app/package.json:10 | "dev": "PORT=9002 webpack-dev-server" | Serves the demo app with hot reload. |  | `{"commands": [{"name": "pnpm compile (the libraries' lib folders)", "at": "nx.json:19"}], "env": [{"name": "PORT", "at": "packages/webpack-build-scripts/webpack.config.base.mjs:37"}]}` |  | not measured |  |  | `{"PORT": "9002"}` |  |  |  | web |  |  |  | 9002 | packages/demo-app/package.json:10 |  |
| starts | @blueprintjs/landing-app | Landing page |  | packages/landing-app | webpack-dev-server | project | dichiarato | packages/landing-app/package.json:9 | "dev": "webpack-dev-server" | Serves the landing page with hot reload. |  | `{"commands": [{"name": "pnpm compile (the libraries' lib folders)", "at": "nx.json:19"}], "env": [{"name": "PORT", "at": "packages/webpack-build-scripts/webpack.config.base.mjs:37"}]}` | packages/landing-app/README.md:9 says http://localhost:8080 after npm start, a script the package no longer has; the shared webpack configuration gives PORT or 9001 | not measured |  |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/table-dev-app | Table dev app |  | packages/table-dev-app | webpack-dev-server | project | dichiarato | packages/table-dev-app/package.json:9 | "dev": "webpack-dev-server" | Serves the two table dev pages with hot reload. |  | `{"commands": [{"name": "pnpm compile (the libraries' lib folders)", "at": "nx.json:19"}], "env": [{"name": "PORT", "at": "packages/webpack-build-scripts/webpack.config.base.mjs:37"}]}` |  | not measured |  |  |  |  |  |  | web |  |  |  | 9001 | packages/webpack-build-scripts/webpack.config.base.mjs:37 |  |
| starts | @blueprintjs/root | Storybook |  | . | storybook, dev, -p, 6006 | project | dichiarato | package.json:37 | "storybook": "storybook dev -p 6006" | Starts Storybook on the library sources through Vite aliases. |  | `{"commands": [{"name": "pnpm compile (preview.tsx imports packages' lib CSS)", "at": ".storybook/preview.tsx:23"}]}` |  | not measured |  |  |  |  |  |  | web |  |  |  | 6006 | package.json:37 |  |
| starts | @blueprintjs/root | Landing page |  | . | npm-run-all, site:clean, -p, copy:*, -s, serve | project | dichiarato | package.json:33 | "site": "npm-run-all site:clean -p 'copy:*' -s serve" | Cleans site/, copies the landing, docs and Storybook builds into it and serves it with http-server. |  | `{"commands": [{"name": "pnpm bundle and pnpm build-storybook", "at": "README.md:135"}]}` | 8080 is http-server's default, named only by the README | not measured |  |  |  |  |  |  | web |  |  |  | 8080 | README.md:140 |  |
| starts | @blueprintjs/root | Landing page | package.json:33 | . | http-server, site | project | dichiarato | package.json:32 | "serve": "http-server site" | Serves the staged site folder. |  |  |  | not measured |  |  |  |  |  |  | web |  |  |  | 8080 | README.md:140 |  |
| starts | @blueprintjs/core |  |  | . | upgrade-blueprint-3.0.0-rename | project | dichiarato | packages/core/package.json:23 | "upgrade-blueprint-3.0.0-rename": "scripts/upgrade-blueprint-3.0.0-rename.sh" | Renames the props, classes and constants of Blueprint 3.0.0 in the files under --path (default .) of an application. |  |  | a bin of the installed package, run in the application's folder; it rewrites files in place | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/core |  |  | . | upgrade-blueprint-2.0.0-rename | project | dichiarato | packages/core/package.json:22 | "upgrade-blueprint-2.0.0-rename": "scripts/upgrade-blueprint-2.0.0-rename.sh" | Renames the identifiers of Blueprint 2.0.0 in an application's files. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | @blueprintjs/docs-data |  |  | packages/docs-data |  | project | dichiarato | .vscode/launch.json:10 | "name": "compile-docs-data" | Runs the docs data compiler under the VS Code Node debugger. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "program": "${workspaceFolder}/packages/docs-data/compile-docs-data.mts", "runtimeArgs": ["--import", "tsx"], "cwd": "${workspaceFolder}/packages/docs-data"}` |
| starts | @blueprintjs/node-build-scripts |  |  | . | assert-package-layout | project | dichiarato | packages/node-build-scripts/package.json:13 | "assert-package-layout": "./assert-package-layout.mjs" | Asserts that the library package in the current folder adheres to the layout spec. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/node-build-scripts |  |  | . | css-dist | project | dichiarato | packages/node-build-scripts/package.json:14 | "css-dist": "./css-dist.mjs" | Runs PostCSS (autoprefixer, comment removal) over compiled CSS for distribution. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/node-build-scripts |  |  | . | es-lint | project | dichiarato | packages/node-build-scripts/package.json:15 | "es-lint": "./es-lint.mjs" | Runs ESLint on the package in the current folder, with optional JUnit report. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/node-build-scripts |  |  | . | generate-css-variables | project | dichiarato | packages/node-build-scripts/package.json:16 | "generate-css-variables": "./generate-css-variables.mjs" | Generates Sass and Less variables files from the CSS variables of the given stylesheets. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/node-build-scripts |  |  | . | sass-compile | project | dichiarato | packages/node-build-scripts/package.json:17 | "sass-compile": "./sass-compile.mjs" | Compiles the Sass files of a folder to CSS, optionally watching. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @blueprintjs/node-build-scripts |  |  | . | sass-lint | project | dichiarato | packages/node-build-scripts/package.json:18 | "sass-lint": "./sass-lint.mjs" | Runs stylelint on the Sass sources of the package in the current folder, with optional JUnit report. |  |  | a bin of the package, called by the other packages' compile, dist and lint scripts in their own folder | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | Port of the webpack dev servers of the four apps; 9001 by default. | no | @blueprintjs/webpack-build-scripts, @blueprintjs/demo-app | starts | packages/webpack-build-scripts/webpack.config.base.mjs:37 | no | packages/webpack-build-scripts/webpack.config.base.mjs:37 | `[{"where": "script", "at": "packages/demo-app/package.json:10", "how": "literal"}]` |  |
| NODE_ENV | production switches the webpack builds to minified bundles with extracted CSS. | no | @blueprintjs/webpack-build-scripts, @blueprintjs/icons | builds, tests | packages/webpack-build-scripts/webpack.config.base.mjs:36, packages/icons/src/next/iconLoaderNext.ts:136 | no |  | `[{"where": "script", "at": "packages/docs-app/package.json:11", "how": "literal"}, {"where": "script", "at": "packages/landing-app/package.json:10", "how": "literal"}, {"where": "script", "at": "packages/demo-app/package.json:11", "how": "literal"}, {"where": "script", "at": "packages/table-dev-app/package.json:10", "how": "literal"}, {"where": "ci", "at": ".circleci/config.yml:127", "how": "literal"}]` |  |
| JUNIT_REPORT_PATH | Folder where es-lint and sass-lint write JUnit XML reports. | no | @blueprintjs/node-build-scripts | tests | packages/node-build-scripts/src/utils.mjs:28 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:109", "how": "literal"}, {"where": "ci", "at": ".circleci/config.yml:178", "how": "literal"}]` | JUnit reports of lint |
| NO_COLOR | Turns off colors in the icon scripts' output. | no | @blueprintjs/icons | builds | packages/icons/scripts/cliLogger.mjs:28 | no |  |  |  |
| FORCE_COLOR | 0 turns off colors in the icon scripts' output. | no | @blueprintjs/icons | builds | packages/icons/scripts/cliLogger.mjs:31 | no |  |  |  |
| CIRCLE_NODE_INDEX | Index of the parallel CircleCI container, which picks the test shard. | no |  | tests | .circleci/config.yml:153, .circleci/config.yml:192 | yes |  | `[{"where": "ci", "at": ".circleci/config.yml:179", "how": "variable"}]` |  |
| CHROMATIC_PROJECT_TOKEN | Project token with which the chromatic CLI uploads the Storybook. | yes |  | tests | .circleci/config.yml:232 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:232", "how": "secret"}]` | Chromatic upload |
| CIRCLECI | Set by CircleCI; the publish script refuses to run without it. | no |  | release | scripts/circle-publish-npm:6 | yes |  | `[{"where": "ci", "at": ".circleci/config.yml:269", "how": "variable"}]` |  |
| CIRCLE_BRANCH | Branch being built: develop, next or release/* publish, next with the next tag. | no |  | release | scripts/circle-publish-npm:13 | yes |  | `[{"where": "ci", "at": ".circleci/config.yml:269", "how": "variable"}]` |  |
| CIRCLE_TAG | Tag being built; a tag publishes as from develop. | no |  | release | scripts/circle-publish-npm:14 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:269", "how": "variable"}]` |  |
| NPM_ID_TOKEN | OIDC identity token for npm trusted publishing, obtained in the deploy-npm job. | yes |  | release | .circleci/config.yml:268 | yes |  | `[{"where": "ci", "at": ".circleci/config.yml:268", "how": "secret"}]` |  |
| GH_TOKEN | The workflow token with which gh reads pull requests and writes the preview comment. | yes |  | release | .github/workflows/preview-comment.yml:90 | yes |  | `[{"where": "ci", "at": ".github/workflows/preview-comment.yml:22", "how": "secret"}]` |  |
| SHA | Commit of the CircleCI status the preview comment is about. | no |  | release | .github/workflows/preview-comment.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/preview-comment.yml:23", "how": "reference"}]` |  |
| TARGET_URL | CircleCI job URL of the status, from which the workflow and job ids are taken. | no |  | release | .github/workflows/preview-comment.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/preview-comment.yml:24", "how": "reference"}]` |  |
| RUN_URL | Link to the failed workflow run in the failure comment. | no |  | release | .github/workflows/preview-comment.yml:136 | no |  | `[{"where": "ci", "at": ".github/workflows/preview-comment.yml:120", "how": "reference"}]` |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, CHANGELOG.md, CONTRIBUTING.md, AGENTS.md, llms.txt, .github/ISSUE_TEMPLATE, .github/PULL_REQUEST_TEMPLATE.md and the package READMEs | documentation, owned only by the root node |
| config/ (shared tsconfig files), nx.json, lerna.json, eslint.config.js, .stylelintrc, .prettierrc.json, .browserslistrc, .editorconfig, .vscode/, .nvmrc, vitest.config.mts | workspace configuration of the root unit, owned by the root node; the flows that use it cite it |
| .palantir/bulldozer.yml (merge bot), .policy.yml beyond its validation in CI, and .circleci/stale.yml (stale issue bot) | configuration read by bots of others outside the repository; no line of the repository shows what they do with it, so no flow is drawn for merging or stale issues |
| packages/*/changelog/@unreleased and .palantir/changelog.yml | the changelog entries Autorelease reads are written by people or bots outside the repository; only empty .gitkeep files are tracked |
| the design token build of Core (build:tokens before compile:css) | it writes the git-ignored src/design-tokens/build folder that the core Sass imports; left inside Core without its own flow |
| the about 300 docs examples, 50 core component folders and 56 core stories | not enumerated as nodes: they are leaves of Examples, Components and Storybook |
| Datetime2 and Labs in a flow | Datetime2 only re-exports Datetime and Labs components import nothing from Core outside tests; both stay nodes without a flow |
| the Storybook build deployed to Chromatic and to blueprintjs.com/storybook | where Chromatic publishes it and which version is on the site is outside the repository |

### Of the graph

| what | class |
| --- | --- |
| no HTTP routes: every interface is a static webpack or Vite bundle; the documentation pages are hash routes built at compile time from packages/docs-data/nav.json and the MDX files, so routes is empty | no_routes |
| the about 300 docs examples, 50 core component folders, 56 stories and the icon set (about 700 icons per size) are not enumerated as entry points | not_enumerated |
| packages/icons/src/generated, packages/docs-data/src/generated, packages/core/src/design-tokens/build and every lib and dist folder are git-ignored and exist only after the build scripts run | generated_not_in_checkout |
| the hyperlinks of the docs header and footer to npmjs.com, GitHub and blueprintjs.com/docs/versions are links a reader follows, not calls of the program | not_a_call |
| @blueprintjs/stylelint-plugin declares itself as a dev dependency (workspace:^), kept as a module edge to itself | self_dependency |
| the root .stylelintrc names @blueprintjs/stylelint-plugin, which the root package.json does not declare: it resolves only through the packages that do | undeclared_link |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | no interface asks for a login | the documentation site, landing page, dev apps and Storybook are static bundles without accounts; only CI holds credentials (Chromatic token, npm OIDC token, GitHub token) | no_login |
| @blueprintjs/root | the Chromatic tests | they need CHROMATIC_PROJECT_TOKEN of the Blueprint Chromatic project, an account of a third party | external_account_required |
| @blueprintjs/colors | the colors library | a library imported by the other packages; it has only a compile watcher | not_started |
| @blueprintjs/datetime | the datetime library | a library rendered by the docs app, the demo app and Storybook | not_started |
| @blueprintjs/datetime2 | the datetime2 re-exports | a library of re-exports | not_started |
| @blueprintjs/icons | the icons library | a library; its scripts generate sources and are prepares | not_started |
| @blueprintjs/labs | the labs library | a library; its start script only runs the compile watcher | not_started |
| @blueprintjs/select | the select library | a library rendered by the docs app, the demo app and Storybook | not_started |
| @blueprintjs/table | the table library | a library rendered by the table dev app, the docs app and the demo app | not_started |
| @blueprintjs/docs-theme | the docs theme | a library rendered by the docs app | not_started |
| @blueprintjs/docs-data | the docs data compiler | a generator run as a prepares step; its module exports the generated JSON | not_started |
| @blueprintjs/eslint-config | the ESLint configuration | configuration loaded by ESLint | not_started |
| @blueprintjs/eslint-plugin | the ESLint rules | a plugin loaded by ESLint | not_started |
| @blueprintjs/stylelint-plugin | the Stylelint rules | a plugin loaded by Stylelint | not_started |
| @blueprintjs/tslint-config | the TSLint configuration | configuration and rules loaded by TSLint | not_started |
| @blueprintjs/test-commons | the test helpers | setup files and helpers loaded by Vitest | not_started |
| @blueprintjs/webpack-build-scripts | the webpack base configuration | configuration imported by the apps' webpack.config.mjs | not_started |
| @blueprintjs/colors | no test file and no test script | packages/colors has no *.test.* file | no_tests |
| @blueprintjs/datetime2 | "test": "exit 0" | no test file under packages/datetime2 | no_tests |
| @blueprintjs/docs-theme | no test file and no test script | packages/docs-theme has no *.test.* file | no_tests |
| @blueprintjs/eslint-config | no test file and no test script | packages/eslint-config has no test | no_tests |
| @blueprintjs/test-commons | "test": "exit 0" | no test file under packages/test-commons | no_tests |
| @blueprintjs/webpack-build-scripts | "test": "exit 0" | no test file under packages/webpack-build-scripts | no_tests |
| @blueprintjs/docs-app | "test": "exit 0" | no test file under packages/docs-app | no_tests |
| @blueprintjs/demo-app | "test": "exit 0" | no test file under packages/demo-app | no_tests |
| @blueprintjs/landing-app | "test": "exit 0" | no test file under packages/landing-app | no_tests |
| @blueprintjs/table-dev-app | "test": "exit 0" | no test file under packages/table-dev-app | no_tests |
| @blueprintjs/docs-app | Documentation site | no browser test drives it | no_ui_tests |
| @blueprintjs/landing-app | Landing page | no browser test drives it | no_ui_tests |
| @blueprintjs/demo-app | Demo app | no browser test drives it | no_ui_tests |
| @blueprintjs/table-dev-app | Table dev app | no browser test drives it | no_ui_tests |
| @blueprintjs/docs-app | the documentation site | a browser bundle served by webpack-dev-server with source maps; no Node process to attach to and no debug configuration | no_debug |
| @blueprintjs/demo-app | the demo app | a browser bundle; no debug configuration | no_debug |
| @blueprintjs/landing-app | the landing page | a browser bundle; no debug configuration | no_debug |
| @blueprintjs/table-dev-app | the table dev app | a browser bundle; no debug configuration | no_debug |
| @blueprintjs/root | Storybook and the site preview | browser pages; no debug configuration | no_debug |
| @blueprintjs/core | the upgrade scripts | bash scripts; no debugger is the convention | no_debug |
| @blueprintjs/root | lint, lint-fix, format, format-check, clean, verify (compile, dist, test, lint, format-check), copy:ci-config, copy:docs-app, copy:landing-app, copy:storybook, site:clean, deploy:site; CI: pnpm dedupe --check, pnpm store prune, pnpm format-check, pnpm lint, the test:typeCheck shard, the policy file validation, scripts/pack-npm, scripts/publish-npm-semver-tagged; lint-staged from .husky/pre-commit; scripts/revert-lerna-publish | lint, format, type check, aggregate verification, packaging and release commands, none of the five kinds | other_kind |
| @blueprintjs/core | lint, lint:scss, lint:es, lint-fix, clean, verify, test:typeCheck, dist:verify, prepack | lint, type check, aggregate verification and packaging | other_kind |
| @blueprintjs/icons | icons:verify, icons:add, icons:format, lint, lint-fix, clean, verify, test:typeCheck, dist:verify; CI: pnpm --filter @blueprintjs/icons icons:verify and test:typeCheck | checks and maintenance of the icon sources, lint and type check | other_kind |
| @blueprintjs/colors | lint, lint:scss, lint:es, lint-fix, clean, verify | lint and aggregate verification | other_kind |
| @blueprintjs/datetime | lint, lint-fix, clean, verify, test:typeCheck, dist:verify | lint, type check and aggregate verification | other_kind |
| @blueprintjs/datetime2 | lint, lint-fix, clean, verify, dist:verify | lint and aggregate verification | other_kind |
| @blueprintjs/select | lint, lint-fix, clean, verify, test:typeCheck, dist:verify | lint, type check and aggregate verification | other_kind |
| @blueprintjs/table | lint, lint-fix, clean, verify, test:typeCheck, dist:verify | lint, type check and aggregate verification | other_kind |
| @blueprintjs/labs | lint, lint-fix, clean, verify | lint and aggregate verification | other_kind |
| @blueprintjs/docs-theme | lint, lint-fix, clean, verify, dist:verify | lint and aggregate verification | other_kind |
| @blueprintjs/docs-data | clean | removes src/generated | other_kind |
| @blueprintjs/eslint-plugin | lint, lint-fix, clean | lint | other_kind |
| @blueprintjs/stylelint-plugin | lint, lint-fix, clean | lint | other_kind |
| @blueprintjs/tslint-config | clean | removes lib | other_kind |
| @blueprintjs/test-commons | lint, lint:es, lint-fix, clean | lint | other_kind |
| @blueprintjs/docs-app | bundle:analyze, clean, lint, lint-fix, verify | bundle analysis, lint and aggregate verification | other_kind |
| @blueprintjs/demo-app | bundle:analyze, clean, lint, lint-fix, verify | bundle analysis, lint and aggregate verification | other_kind |
| @blueprintjs/landing-app | clean, lint, lint-fix, verify | lint and aggregate verification | other_kind |
| @blueprintjs/table-dev-app | clean, lint, lint-fix, verify | lint and aggregate verification | other_kind |
| @blueprintjs/root | the version bumps and tags that deploy-npm publishes | the Autorelease bot creates them from .palantir/autorelease.yml and changelog entries; its behaviour lives outside the repository | outside_repository |
