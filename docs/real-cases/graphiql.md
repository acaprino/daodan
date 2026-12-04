# GraphiQL (`graphiql`)

Written by `python tests/references/case_pages.py` from the references in `examples/graphiql/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/graphql/graphiql |
| commit | 7a6311da0c617e7d2759b59036442c6ef26ced3d |
| licence | MIT |
| why | The GraphiQL pnpm and Turbo monorepo (the in-browser GraphQL IDE, its React SDK, toolkit and plugins, the GraphQL language service, LSP server and CLI, Monaco and CodeMirror modes, three VS Code extensions, a Netlify function and ten examples, four of them outside the workspace), proving a library suite whose only runnable parts are a demo page with its Express test server, Storybooks, examples and editor extensions, with workspace links by semver range, an import map as a manifest, and CI, release and scheduled workflows. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 81 |
| flows | 21 |
| flow steps | 80 |
| modules | 31 |
| entry points | 74 |
| routes joined to callers | 10 |
| external calls | 21 |
| stores | 20 |
| declared commands | 136 |
| proposed commands | 5 |
| environment variables | 16 |
| of which secret | 3 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GraphiQL | altro |  |  |  | The GraphiQL suite: the in-browser GraphQL IDE with its SDK, toolkit and plugins, the GraphQL language service, server and CLI, editor modes, VS Code extensions, a demo app, examples and the build and release automation. | . | `[{"at": "package.json:2", "has": "graphiql-monorepo"}]` |  |  |  |  |  |  |
| GraphQL developer | attore | external |  |  | A person who writes and runs GraphQL operations in GraphiQL, in an editor or in VS Code. |  | `[{"at": "packages/graphiql-react/src/components/execute-button/index.tsx:138", "has": "onClick={isRunning ? onStop : onRun}"}]` | packages/graphiql-react/src/components/execute-button/index.tsx:138, packages/vscode-graphql-execution/src/providers/exec-codelens.ts:43 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Who builds, versions and releases the packages and the extensions. |  | `[{"at": "package.json:45", "has": "pnpm changeset publish"}]` | package.json:45, .changeset/config.json |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs GraphiQL, the demo page, the Storybooks and the examples, and keeps their localStorage. |  | `[{"at": "packages/graphiql-e2e/package.json:17", "has": "cypress run --browser chrome"}]` | .browserslistrc, packages/graphiql-e2e/cypress.config.ts:17 |  |  |  |  |  |
| VS Code | dispositivo | external |  |  | The desktop editor that hosts the three GraphQL extensions. |  | `[{"at": "packages/vscode-graphql/package.json:36", "has": "\"vscode\": \"^1.63.0\""}]` | packages/vscode-graphql/package.json:36, packages/vscode-graphql-execution/package.json:10, packages/vscode-graphql-syntax/package.json:10 |  |  |  |  |  |
| GraphQL API | servizio o API | external |  |  | Any GraphQL server a user points GraphiQL or the execution extension at. |  | `[{"at": "packages/graphiql-toolkit/src/create-fetcher/lib.ts:194", "has": "await httpFetch(url, {"}]` | packages/graphiql-toolkit/src/create-fetcher/lib.ts:194, packages/graphiql-toolkit/src/create-transport/createTransport.ts:422, packages/vscode-graphql-execution/src/helpers/network.ts:76 | piattaforma di integrazione | the GraphQL endpoint the operations and the introspection run against | GraphQL over HTTP (multipart for incremental delivery) and subscriptions over graphql-ws |  |  |
| Countries GraphQL API | servizio o API | external |  |  | The public countries.trevorblades.com GraphQL API. |  | `[{"at": "examples/monaco-graphql-nextjs/src/constants.ts:8", "has": "https://countries.trevorblades.com"}]` | examples/graphiql-webpack/src/index.jsx:13, examples/graphiql-cdn/index.html:111, examples/monaco-graphql-nextjs/src/constants.ts:8 | piattaforma di integrazione | public sample GraphQL endpoint of the webpack, CDN and Monaco examples | GraphQL over HTTP from the page |  |  |
| NASA Earthdata GraphQL API | servizio o API | external |  |  | The public graphql.earthdata.nasa.gov GraphQL API. |  | `[{"at": "examples/graphiql-vite/src/App.jsx:6", "has": "graphql.earthdata.nasa.gov"}]` | examples/graphiql-vite/src/App.jsx:6, examples/graphiql-nextjs/src/app/graphiql.tsx:11, examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx:16 | piattaforma di integrazione | public sample GraphQL endpoint of the Vite, Next.js and React Router examples | GraphQL over HTTP from the page |  |  |
| GitHub GraphQL API | servizio o API | external |  |  | GitHub's GraphQL API, reached from the Monaco webpack example. |  | `[{"at": "examples/monaco-graphql-webpack/src/schema.ts:11", "has": "https://api.github.com/graphql"}]` | examples/monaco-graphql-webpack/src/schema.ts:11, examples/monaco-graphql-webpack/src/schema.ts:83 | piattaforma di integrazione | default schema and endpoint of the Monaco webpack example | introspection and operations over HTTP with a GitHub OAuth token | github |  |
| SpaceX GraphQL API | servizio o API | external |  |  | The api.spacex.land GraphQL API offered by the schema picker. |  | `[{"at": "examples/monaco-graphql-webpack/src/schema.ts:24", "has": "https://api.spacex.land/graphql"}]` | examples/monaco-graphql-webpack/src/schema.ts:24 | piattaforma di integrazione | second schema to choose in the Monaco webpack example | introspection over HTTP |  |  |
| esm.sh | servizio o API | external |  |  | The esm.sh module CDN. |  | `[{"at": "examples/graphiql-cdn/index.html:79", "has": "https://esm.sh/react@19.3.1"}]` | examples/graphiql-cdn/index.html:76, .github/scripts/update-cdn-versions.mjs:58 | provider | CDN that serves GraphiQL, React and graphql as ES modules to the CDN example | import map of module URLs with integrity hashes |  |  |
| npm registry | servizio o API | external |  |  | The public npm registry. |  | `[{"at": ".github/scripts/update-cdn-versions.mjs:40", "has": "https://registry.npmjs.org/"}]` | package.json:45, .github/scripts/update-cdn-versions.mjs:40 | provider | where the packages are published and where the CDN script reads the latest versions | changeset publish, and HTTP reads of dist-tags |  |  |
| Netlify | servizio o API | external |  |  | Netlify, which builds and hosts the demo site. |  | `[{"at": "netlify.toml:4", "has": "publish = \"packages/graphiql\""}]` | netlify.toml:4, packages/graphiql-e2e/src/e2e.ts:77 | provider | hosting of the demo site and its GraphQL function | builds with the command of netlify.toml, serves packages/graphiql and runs the function | netlify |  |
| Github Actions | servizio o API | external |  |  | GitHub's CI service that runs the four workflows. |  | `[{"at": ".github/workflows/pr.yml:1", "has": "name: PR"}]` | .github/workflows/pr.yml:1, .github/workflows/release.yml:1, .github/workflows/update-cdn-example.yml:6 | provider | continuous integration, release and scheduled jobs | workflows of .github/workflows | github.actions |  |
| GitHub Releases | servizio o API | external |  |  | The GitHub releases of the repository. |  | `[{"at": "scripts/release-vscode.mts:93", "has": "['release', 'upload', tag, path, '--clobber']"}]` | scripts/release-vscode.mts:93, .github/workflows/release.yml:79 | provider | where the .vsix files of the extensions are attached | gh release upload from the release workflow | github |  |
| Visual Studio Marketplace | servizio o API | external |  |  | Microsoft's marketplace of VS Code extensions. |  | `[{"at": "scripts/release-vscode.mts:108", "has": "publishVSIX(path, { pat, skipDuplicate: true })"}]` | scripts/release-vscode.mts:108, .github/workflows/release.yml:99 | provider | store of the VS Code extensions | vsce publish with a personal access token |  |  |
| Open VSX Registry | servizio o API | external |  |  | The Open VSX registry of editor extensions. |  | `[{"at": "scripts/release-vscode.mts:118", "has": "ovsxPublish({"}]` | scripts/release-vscode.mts:118, .github/workflows/release.yml:101 | provider | open registry of the VS Code extensions | ovsx publish with a personal access token |  |  |
| pkg.pr.new | servizio o API | external |  |  | The pkg.pr.new service of installable pull-request builds. |  | `[{"at": ".github/workflows/pr.yml:221", "has": "pkg-pr-new publish"}]` | .github/workflows/pr.yml:221 | provider | preview packages of each pull request | pnpm dlx pkg-pr-new publish from CI |  |  |
| Workspace GraphQL project | filesystem | external |  |  | The user's project on disk: its graphql-config file, schema files and documents with GraphQL. |  | `[{"at": "packages/graphql-language-service-server/src/GraphQLCache.ts:98", "has": "loadConfig({"}]` | packages/graphql-language-service-server/src/GraphQLCache.ts:98, packages/vscode-graphql-execution/src/providers/exec-content.ts:254, packages/graphql-language-service-cli/src/client.ts:177 |  |  |  |  |  |
| Schema cache folder | filesystem | external |  |  | The graphql-language-service folder under the system's temporary directory where the server writes each project's schema as a file. |  | `[{"at": "packages/graphql-language-service-server/src/MessageProcessor.ts:137", "has": "'graphql-language-service'"}]` | packages/graphql-language-service-server/src/MessageProcessor.ts:137, packages/graphql-language-service-server/src/MessageProcessor.ts:1208 |  |  |  |  |  |
| Collections JSON file | filesystem | external |  |  | The graphiql-collections.json file a person downloads and imports again. |  | `[{"at": "packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31", "has": "graphiql-collections.json"}]` | packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31, packages/graphiql-plugin-collections/src/components/import-dialog.tsx:53 |  |  |  |  |  |
| GraphiQL IDE | applicazione |  | GraphiQL | Browser | The ready-made IDE component (package graphiql): the React SDK's editors with the documentation explorer, history, query builder and collections plugins. | packages/graphiql | `[{"at": "packages/graphiql/src/GraphiQL.tsx:140", "has": "<GraphiQLProvider"}, {"at": "packages/graphiql/src/GraphiQL.tsx:56", "has": "DEFAULT_PLUGINS"}]` |  |  |  |  |  |  |
| Editor workspace | schermata |  | GraphiQL IDE | Browser | The tabs with the operation, variables and headers editors, the Run button and the activity bar. | packages/graphiql-react/src/components/operation-editor.tsx, packages/graphiql-react/src/components/variables-editor.tsx, packages/graphiql-react/src/components/request-headers-editor.tsx, packages/graphiql-react/src/components/tabs, packages/graphiql-react/src/components/execute-button, packages/graphiql-react/src/components/top-bar, packages/graphiql-react/src/components/var-headers-strip, packages/graphiql/src/ui | `[{"at": "packages/graphiql-react/src/components/operation-editor.tsx:94", "has": "export const OperationEditor"}]` |  |  |  |  |  |  |
| Response pane | schermata |  | GraphiQL IDE | Browser | The response of the last run as JSON or as a table, with status, headers and timing. | packages/graphiql-react/src/components/response-editor | `[{"at": "packages/graphiql-react/src/components/response-editor/index.tsx:41", "has": "export const ResponseEditor"}]` |  |  |  |  |  |  |
| Settings dialog | schermata |  | GraphiQL IDE | Browser | Theme, density, font size and header persistence. | packages/graphiql-react/src/components/settings-dialog, packages/graphiql-react/src/hooks/use-graphiql-settings.ts | `[{"at": "packages/graphiql-react/src/components/settings-dialog/index.tsx:181", "has": "onChange={setTheme}"}]` |  |  |  |  |  |  |
| Documentation explorer | schermata |  | GraphiQL IDE | Browser | The browsable and searchable documentation of the schema's types, fields and directives. | packages/graphiql-plugin-doc-explorer/src | `[{"at": "packages/graphiql-plugin-doc-explorer/src/components/doc-explorer.tsx:24", "has": "'schema'"}]` |  |  |  |  |  |  |
| History | schermata |  | GraphiQL IDE | Browser | The list of operations run, with favourites. | packages/graphiql-plugin-history/src | `[{"at": "packages/graphiql-plugin-history/src/components.tsx:21", "has": "useHistory()"}]` |  |  |  |  |  |  |
| Collections | schermata |  | GraphiQL IDE | Browser | Named collections of saved operations, with save, open, export and import. | packages/graphiql-plugin-collections/src | `[{"at": "packages/graphiql-plugin-collections/src/components/save-dialog.tsx:37", "has": "commitSaveDialog"}]` |  |  |  |  |  |  |
| Query builder | schermata |  | GraphiQL IDE | Browser | A tree of the schema's fields whose checkboxes write the operation. | packages/graphiql-plugin-query-builder/src | `[{"at": "packages/graphiql-plugin-query-builder/src/components/use-working-document.ts:151", "has": "queryEditor.setValue(printed)"}]` |  |  |  |  |  |  |
| Code exporter | schermata |  | GraphiQL IDE | Browser | An optional plugin that shows the current operations as code snippets. | packages/graphiql-plugin-code-exporter/src | `[{"at": "packages/graphiql-plugin-code-exporter/src/index.tsx:18", "has": "query={operationsString}"}]` |  |  |  |  |  |  |
| Editor tabs | entità |  | GraphiQL IDE | Browser | The open tabs with their operation, variables and headers, kept in localStorage. | packages/graphiql-react/src/utility/tabs.ts, store:localStorage/graphiql:tabState, store:localStorage/graphiql:query, store:localStorage/graphiql:variables, store:localStorage/graphiql:headers | `[{"at": "packages/graphiql-react/src/constants.ts:55", "has": "tabs: 'tabState'"}]` |  |  |  |  |  |  |
| IDE preferences | entità |  | GraphiQL IDE | Browser | Theme, density, font size, open plugin, response view and header persistence. | packages/graphiql-react/src/constants.ts, store:localStorage/graphiql:settings, store:localStorage/graphiql:theme, store:localStorage/graphiql:visiblePlugin, store:localStorage/graphiql:shouldPersistHeaders, store:localStorage/graphiql:responseView, store:localStorage/graphiql:transportUpgradeBannerDismissed | `[{"at": "packages/graphiql-react/src/hooks/use-graphiql-settings.ts:17", "has": "'graphiql:settings'"}]` |  |  |  |  |  |  |
| Operation history | entità |  | GraphiQL IDE | Browser | The operations run and the favourites. | packages/graphiql-toolkit/src/storage/history.ts, packages/graphiql-toolkit/src/storage/query.ts, store:localStorage/graphiql:queries, store:localStorage/graphiql:favorites | `[{"at": "packages/graphiql-toolkit/src/storage/history.ts:22", "has": "'queries'"}]` |  |  |  |  |  |  |
| Collection | entità |  | GraphiQL IDE | Browser | A named group of saved operations, and the links of tabs to saved items. | packages/graphiql-plugin-collections/src/storage, packages/graphiql-plugin-collections/src/types.ts, store:localStorage/graphiql:collections, store:localStorage/graphiql:collections:tab-links | `[{"at": "packages/graphiql-plugin-collections/src/storage/local-storage.ts:3", "has": "'graphiql:collections'"}]` |  |  |  |  |  |  |
| React SDK | funzionalità |  | GraphiQL |  | @graphiql/react: the provider, the zustand stores, the Monaco editors and the UI components GraphiQL is built from. | packages/graphiql-react | `[{"at": "packages/graphiql-react/package.json:2", "has": "@graphiql/react"}]` |  |  |  |  |  |  |
| GraphiQL provider | funzionalità |  | React SDK |  | Creates the stores from the props and from storage, restores the tabs and starts the introspection. | packages/graphiql-react/src/components/provider.tsx | `[{"at": "packages/graphiql-react/src/components/provider.tsx:400", "has": "void actions.introspect();"}]` |  |  |  |  |  |  |
| Execution store | funzionalità |  | React SDK |  | Runs the active operation through the transport or the legacy fetcher and writes the response. | packages/graphiql-react/src/stores/execution.ts | `[{"at": "packages/graphiql-react/src/stores/execution.ts:347", "has": "async run()"}]` |  |  |  |  |  |  |
| Schema store | funzionalità |  | React SDK |  | Sends the introspection query and builds the client schema. | packages/graphiql-react/src/stores/schema.ts | `[{"at": "packages/graphiql-react/src/stores/schema.ts:60", "has": "async introspect()"}]` |  |  |  |  |  |  |
| Editor store | funzionalità |  | React SDK |  | The state of tabs, editors, plugins and theme, and their writes to storage. | packages/graphiql-react/src/stores/editor.ts, packages/graphiql-react/src/stores/theme.ts, packages/graphiql-react/src/stores/plugin.ts, packages/graphiql-react/src/stores/storage.ts | `[{"at": "packages/graphiql-react/src/stores/editor.ts:554", "has": "storage.set(STORAGE_KEY.tabs, serializedTabs)"}]` |  |  |  |  |  |  |
| Monaco setup | funzionalità |  | React SDK |  | Loads Monaco and monaco-graphql and wires the web workers for Vite, webpack and esm.sh. | packages/graphiql-react/src/stores/monaco.ts, packages/graphiql-react/src/setup-workers | `[{"at": "packages/graphiql-react/src/stores/monaco.ts:85", "has": "initializeMode({"}]` |  |  |  |  |  |  |
| Toolkit | funzionalità |  | GraphiQL |  | @graphiql/toolkit: transports and fetchers, storage API and GraphQL helpers. | packages/graphiql-toolkit | `[{"at": "packages/graphiql-toolkit/package.json:2", "has": "@graphiql/toolkit"}]` |  |  |  |  |  |  |
| Transport | funzionalità |  | Toolkit |  | Sends operations over HTTP (with method discovery and multipart incremental delivery) and subscriptions through a graphql-ws or graphql-sse client. | packages/graphiql-toolkit/src/create-transport, packages/graphiql-toolkit/src/create-fetcher | `[{"at": "packages/graphiql-toolkit/src/create-transport/createTransport.ts:85", "has": "export function createTransport"}]` |  |  |  |  |  |  |
| Storage API | funzionalità |  | Toolkit |  | A namespaced wrapper of localStorage, and the history and favourites stores. | packages/graphiql-toolkit/src/storage | `[{"at": "packages/graphiql-toolkit/src/storage/base.ts:141", "has": "STORAGE_NAMESPACE = 'graphiql'"}]` |  |  |  |  |  |  |
| Language service | funzionalità |  | GraphiQL |  | graphql-language-service: the online parser and the diagnostics, autocomplete, hover, definition and outline shared by every editor integration. | packages/graphql-language-service | `[{"at": "packages/graphql-language-service/src/interface/getDiagnostics.ts:58", "has": "export function getDiagnostics"}]` |  |  |  |  |  |  |
| Monaco GraphQL mode | funzionalità |  | GraphiQL |  | monaco-graphql: the GraphQL language for the Monaco editor, with its providers and worker manager. | packages/monaco-graphql | `[{"at": "packages/monaco-graphql/src/languageFeatures.ts:127", "has": "worker.doValidation"}]` |  |  |  |  |  |  |
| GraphQL worker | funzionalità |  | Monaco GraphQL mode |  | The web worker that validates, completes and hovers GraphQL documents against the schema. | packages/monaco-graphql/src/GraphQLWorker.ts, packages/monaco-graphql/src/graphql.worker.ts, packages/monaco-graphql/src/LanguageService.ts | `[{"at": "packages/monaco-graphql/src/GraphQLWorker.ts:38", "has": "public async doValidation"}]` |  |  |  |  |  |  |
| CodeMirror 5 mode | funzionalità |  | GraphiQL |  | codemirror-graphql: GraphQL mode, hint, lint, info and jump add-ons for CodeMirror 5, with a legacy CodeMirror 6 mode. | packages/codemirror-graphql | `[{"at": "packages/codemirror-graphql/src/hint.ts:20", "has": "getAutocompleteSuggestions"}]` |  |  |  |  |  |  |
| CodeMirror 6 extension | funzionalità |  | GraphiQL |  | cm6-graphql: a Lezer grammar and completion, lint and jump extensions for CodeMirror 6. | packages/cm6-graphql | `[{"at": "packages/cm6-graphql/src/completions.ts:3", "has": "getAutocompleteSuggestions"}]` |  |  |  |  |  |  |
| Language server | servizio o API |  | GraphiQL |  | graphql-language-service-server: the GraphQL Language Server Protocol server over node IPC, stdio or a socket. | packages/graphql-language-service-server | `[{"at": "packages/graphql-language-service-server/src/startServer.ts:99", "has": "switch (finalOptions.method)"}]` |  |  |  |  |  |  |
| Message processor | servizio o API |  | Language server |  | Handles the LSP requests and notifications: diagnostics, completion, hover, definition, symbols. | packages/graphql-language-service-server/src/startServer.ts, packages/graphql-language-service-server/src/MessageProcessor.ts, packages/graphql-language-service-server/src/GraphQLLanguageService.ts | `[{"at": "packages/graphql-language-service-server/src/startServer.ts:259", "has": "messageProcessor.handleCompletionRequest(params)"}]` |  |  |  |  |  |  |
| Project cache | funzionalità |  | Language server |  | Loads graphql-config and keeps each project's schema and fragments. | packages/graphql-language-service-server/src/GraphQLCache.ts | `[{"at": "packages/graphql-language-service-server/src/GraphQLCache.ts:635", "has": "await projectConfig.getSchema()"}]` |  |  |  |  |  |  |
| Embedded GraphQL extraction | funzionalità |  | Language server |  | Finds GraphQL in JavaScript, TypeScript, Vue, Svelte and Astro files. | packages/graphql-language-service-server/src/findGraphQLTags.ts, packages/graphql-language-service-server/src/parsers | `[{"at": "packages/graphql-language-service-server/src/findGraphQLTags.ts:30", "has": "export async function findGraphQLTags"}]` |  |  |  |  |  |  |
| Language server CLI | funzionalità |  | GraphiQL |  | The graphql-lsp command: server, validate, autocomplete and outline. | packages/graphql-language-service-cli | `[{"at": "packages/graphql-language-service-cli/src/cli.ts:40", "has": ".command('server'"}]` |  |  |  |  |  |  |
| VS Code GraphQL extension | applicazione |  | GraphiQL | VS Code | vscode-graphql: starts the language server for the workspace and shows its diagnostics, completion and status. | packages/vscode-graphql | `[{"at": "packages/vscode-graphql/src/extension.ts:121", "has": "new LanguageClient("}]` |  |  |  |  |  |  |
| VS Code execution extension | applicazione |  | GraphiQL | VS Code | vscode-graphql-execution: runs the operations of a file against an endpoint of graphql-config. | packages/vscode-graphql-execution | `[{"at": "packages/vscode-graphql-execution/src/extension.ts:67", "has": "vscode-graphql-execution.contentProvider"}]` |  |  |  |  |  |  |
| Execute CodeLens | schermata |  | VS Code execution extension | VS Code | The Execute Query, Mutation or Subscription link above each operation. | packages/vscode-graphql-execution/src/providers/exec-codelens.ts, packages/vscode-graphql-execution/src/helpers/source.ts | `[{"at": "packages/vscode-graphql-execution/src/providers/exec-codelens.ts:43", "has": "Execute ${capitalize"}]` |  |  |  |  |  |  |
| Execution result panel | schermata |  | VS Code execution extension | VS Code | The webview that asks for variables, picks the endpoint, sends the operation and shows the result. | packages/vscode-graphql-execution/src/providers/exec-content.ts, packages/vscode-graphql-execution/src/helpers/network.ts | `[{"at": "packages/vscode-graphql-execution/src/extension.ts:71", "has": "createWebviewPanel"}]` |  |  |  |  |  |  |
| VS Code syntax extension | funzionalità |  | GraphiQL |  | vscode-graphql-syntax: TextMate grammars for GraphQL files and GraphQL embedded in JavaScript, Markdown, PHP, Python, Reason, ReScript and Scala. | packages/vscode-graphql-syntax | `[{"at": "packages/vscode-graphql-syntax/package.json:51", "has": "\"grammars\""}]` |  |  |  |  |  |  |
| Demo app | applicazione |  | GraphiQL | Browser | graphiql-e2e: the GraphiQL page of the Netlify demo, of the Vite dev server and of the Cypress tests, with its test GraphQL server. | packages/graphiql-e2e | `[{"at": "packages/graphiql-e2e/package.json:2", "has": "graphiql-e2e"}]` |  |  |  |  |  |  |
| Demo page | schermata |  | Demo app | Browser | GraphiQL with query, variables and headers mirrored in the URL, pointed at /graphql locally and at the Netlify function when deployed. | packages/graphiql-e2e/src, packages/graphiql-e2e/index.html | `[{"at": "packages/graphiql-e2e/src/e2e.ts:91", "has": "transport: createTransport({"}]` |  |  |  |  |  |  |
| E2E test server | servizio o API |  | Demo app |  | Express server with the test schema over HTTP (graphql-helix) and WebSocket (graphql-ws), serving the built demo or redirecting to Vite. | packages/graphiql-e2e/test | `[{"at": "packages/graphiql-e2e/test/e2e-server.js:55", "has": "app.post('/graphql', handler);"}, {"at": "packages/graphiql-e2e/test/e2e-server.js:96", "has": "path: '/subscriptions'"}]` |  |  |  |  |  | GET /graphql, POST /graphql, GET /subscriptions, GET /resources, GET / |
| Cypress suite | altro |  | Demo app |  | The end-to-end and accessibility tests that drive the demo page in Chrome. | packages/graphiql-e2e/cypress, packages/graphiql-e2e/cypress.config.ts | `[{"at": "packages/graphiql-e2e/cypress.config.ts:17", "has": "baseUrl: `http://localhost:${port}`"}]` |  |  |  |  |  |  |
| Netlify GraphQL function | servizio o API |  | GraphiQL | Netlify | The serverless GraphQL endpoint of the deployed demo, with the test schema and buffered incremental delivery and no subscriptions. | functions | `[{"at": "functions/graphql.ts:137", "has": "export const handler = createHandler({"}]` |  |  |  |  |  | GET /.netlify/functions/graphql, POST /.netlify/functions/graphql, OPTIONS /.netlify/functions/graphql |
| Component Storybooks | applicazione |  | GraphiQL | Browser | Storybooks of the React SDK (with the history and query builder stories) and of the documentation explorer and query builder plugins. | packages/graphiql-react/.storybook, packages/graphiql-plugin-doc-explorer/.storybook, packages/graphiql-plugin-query-builder/.storybook | `[{"at": "packages/graphiql-react/.storybook/main.ts:6", "has": "graphiql-plugin-history/src"}]` |  |  |  |  |  |  |
| Examples | altro |  | GraphiQL |  | Ten integration examples, six in the pnpm workspace and four standalone. | examples | `[{"at": "pnpm-workspace.yaml:8", "has": "examples/graphiql-vite"}]` |  |  |  |  |  |  |
| GraphiQL Vite example | applicazione |  | Examples | Browser | GraphiQL in a Vite app against the NASA Earthdata API. | examples/graphiql-vite | `[{"at": "examples/graphiql-vite/src/App.jsx:6", "has": "graphql.earthdata.nasa.gov"}]` |  |  |  |  |  |  |
| GraphiQL React Router example | applicazione |  | Examples | Browser | GraphiQL rendered on the client in a React Router framework app. | examples/graphiql-vite-react-router | `[{"at": "examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx:16", "has": "graphql.earthdata.nasa.gov"}]` |  |  |  |  |  |  |
| GraphiQL Next.js example | applicazione |  | Examples | Browser | Standalone Next.js App Router example outside the workspace. | examples/graphiql-nextjs | `[{"at": "examples/graphiql-nextjs/src/app/graphiql.tsx:11", "has": "graphql.earthdata.nasa.gov"}]` |  |  |  |  |  |  |
| GraphiQL webpack example | applicazione |  | Examples | Browser | GraphiQL built with webpack, with a server-select plugin and the code exporter; staged into the demo site. | examples/graphiql-webpack | `[{"at": "examples/graphiql-webpack/src/index.jsx:62", "has": "createTransport({ url: currentUrl })"}]` |  |  |  |  |  |  |
| GraphiQL CDN example | applicazione |  | Examples | Browser | A single HTML page that loads GraphiQL from esm.sh through an import map. | examples/graphiql-cdn | `[{"at": "examples/graphiql-cdn/index.html:76", "has": "type=\"importmap\""}]` |  |  |  |  |  |  |
| Monaco GraphQL webpack example | applicazione |  | Examples | Browser | monaco-graphql editors over the GitHub or SpaceX schema, with GitHub OAuth login via Netlify; staged into the demo site. | examples/monaco-graphql-webpack | `[{"at": "examples/monaco-graphql-webpack/src/index.ts:20", "has": "renderGithubLoginButton()"}]` |  |  |  |  |  |  |
| Monaco GraphQL Next.js example | applicazione |  | Examples | Browser | monaco-graphql in a Next.js app against the Countries API. | examples/monaco-graphql-nextjs | `[{"at": "examples/monaco-graphql-nextjs/src/editor.tsx:29", "has": "createTransport({"}]` |  |  |  |  |  |  |
| Monaco GraphQL Vite example | applicazione |  | Examples | Browser | The same editor as the Next.js example, its sources symbolic links to it, built with Vite. | examples/monaco-graphql-react-vite | `[{"at": "examples/monaco-graphql-react-vite/index.html:23", "has": "/src/index.tsx"}]` |  |  |  |  |  |  |
| CodeMirror 6 Parcel example | applicazione |  | Examples | Browser | Standalone Parcel page with a CodeMirror 6 editor using cm6-graphql. | examples/cm6-graphql-parcel | `[{"at": "examples/cm6-graphql-parcel/package.json:8", "has": "parcel src/index.html -p 8080"}]` |  |  |  |  |  |  |
| CodeMirror legacy Parcel example | applicazione |  | Examples | Browser | Standalone Parcel page with the legacy codemirror-graphql mode in CodeMirror 6. | examples/cm6-graphql-legacy-parcel | `[{"at": "examples/cm6-graphql-legacy-parcel/package.json:8", "has": "parcel src/index.html -p 8080"}]` |  |  |  |  |  |  |
| Build and release automation | altro |  | GraphiQL |  | Turbo tasks, CI and release workflows, release and maintenance scripts, shared configuration and the Netlify build. | .github, scripts, resources, turbo.json, netlify.toml, .changeset, typedoc.json, babel.config.js | `[{"at": "turbo.json:11", "has": "\"build\": {"}]` |  |  |  |  |  |  |
| PR workflow | altro |  | Build and release automation | Github Actions | Build, spelling, format, lint, unit tests, type checks, package consumers, GraphQL 16 compatibility, Cypress, licence check and canary packages on every pull request. | .github/workflows/pr.yml, .github/actions/turbo-cache | `[{"at": ".github/workflows/pr.yml:3", "has": "pull_request:"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Build and release automation | Github Actions | Changesets version pull request or npm publish, then .vsix build, GitHub release upload and marketplace publication. | .github/workflows/release.yml, scripts/release-vscode.mts, scripts/prepublish.sh | `[{"at": ".github/workflows/release.yml:57", "has": "changesets/action@v2"}]` |  |  |  |  |  |  |
| GraphQL compatibility workflow | altro |  | Build and release automation | Github Actions | Builds and tests against graphql ^16, 16.11.0 and ^17 on every push to main. | .github/workflows/pr-graphql-compat-check.yml, scripts/set-resolution.mts | `[{"at": ".github/workflows/pr-graphql-compat-check.yml:51", "has": "pnpm repo:resolve graphql@"}]` |  |  |  |  |  |  |
| CDN example update | lavoro a orario |  | Build and release automation | Github Actions | Every Monday at 10:00 UTC, on a release or by hand: regenerates the CDN example with the latest versions and hashes and opens a pull request. | .github/workflows/update-cdn-example.yml, .github/scripts/update-cdn-versions.mjs | `[{"at": ".github/workflows/update-cdn-example.yml:6", "has": "cron: '0 10 * * 1'"}]` |  |  |  |  |  |  |
| Demo site build | altro |  | Build and release automation | Netlify | Builds the packages, the extension bundles, the API docs and the demos into packages/graphiql for Netlify. | netlify.toml, scripts/stage-demo.mts, typedoc.json | `[{"at": "netlify.toml:7", "has": "pnpm build-demo"}]` |  |  |  |  |  |  |

## 4. Flows

### Operation run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Editor workspace, Execution store, Transport, GraphQL API, Response pane |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor workspace | Run button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiamata | GraphQL API | the operation runs on the server |
| valore mostrato | Response pane | the response is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Editor workspace | click on Run or Ctrl-Enter | attiva | packages/graphiql-react/src/components/execute-button/index.tsx:138 | onClick={isRunning ? onStop : onRun} |
| 2 | Editor workspace | Execution store | run of the active operation | chiama | packages/graphiql-react/src/components/execute-button/index.tsx:38 | onRun={run} |
| 3 | Execution store | Transport | query, variables, operation name and headers | chiama | packages/graphiql-react/src/stores/execution.ts:522 | transport.send({ |
| 4 | Transport | GraphQL API | GraphQL request over HTTP, or a subscription through graphql-ws | chiama | packages/graphiql-toolkit/src/create-fetcher/lib.ts:194 | await httpFetch(url, { |
| 5 | Execution store | Response pane | formatted response or stream of results | scrive | packages/graphiql-react/src/stores/execution.ts:411 | responseEditor?.setValue(value) |

### Schema introspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | GraphiQL provider, Schema store, Transport, GraphQL API, Documentation explorer, Editor workspace, GraphQL worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | GraphiQL provider | the IDE mounts, or the schema is reloaded |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Documentation explorer | types and fields listed |
| cambio di stato | GraphQL worker | completion and validation use the schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphiQL provider | Schema store | introspection on mount and on Shift-Ctrl-R | chiama | packages/graphiql-react/src/components/provider.tsx:400 | void actions.introspect(); |
| 2 | Schema store | Transport | introspection query | chiama | packages/graphiql-react/src/stores/schema.ts:107 | transport.send({ |
| 3 | Transport | GraphQL API | introspection request | chiama | packages/graphiql-toolkit/src/create-fetcher/lib.ts:194 | await httpFetch(url, { |
| 4 | Schema store | Documentation explorer | client schema | legge | packages/graphiql-plugin-doc-explorer/src/components/doc-explorer.tsx:24 | 'schema' |
| 5 | Schema store | Editor workspace | client schema | legge | packages/graphiql-react/src/components/operation-editor.tsx:125 | 'schema' |
| 6 | Editor workspace | GraphQL worker | schema configuration of the operation model | chiama | packages/graphiql-react/src/components/operation-editor.tsx:381 | monacoGraphQL.setSchemaConfig([ |

### Live validation and completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Editor workspace, Monaco GraphQL mode, GraphQL worker, Language service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor workspace | text typed in the operation editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Editor workspace | errors underlined in the editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Editor workspace | typing in the operation editor | attiva | packages/graphiql-react/src/components/operation-editor.tsx:326 | const query = editor.getValue(); |
| 2 | Editor workspace | Monaco GraphQL mode | diagnostic settings of the operation model | chiama | packages/graphiql-react/src/components/operation-editor.tsx:313 | monacoGraphQL.setDiagnosticSettings |
| 3 | Monaco GraphQL mode | GraphQL worker | validation request for the model | chiama | packages/monaco-graphql/src/languageFeatures.ts:127 | worker.doValidation |
| 4 | GraphQL worker | Language service | document and schema | chiama | packages/monaco-graphql/src/LanguageService.ts:248 | return getDiagnostics( |
| 5 | Monaco GraphQL mode | Editor workspace | diagnostic markers | scrive | packages/monaco-graphql/src/languageFeatures.ts:128 | editor.setModelMarkers |

### Tab persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Editor workspace, GraphiQL provider, Editor store, Editor tabs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor workspace | an editor changes |
| avvio di un processo | GraphiQL provider | the IDE mounts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Editor tabs | tabs saved in localStorage |
| valore mostrato | GraphiQL provider | the tabs come back on the next visit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor workspace | Editor tabs | text of the operation | scrive | packages/graphiql-react/src/components/operation-editor.tsx:327 | storage.set(STORAGE_KEY.query, query) |
| 2 | GraphiQL provider | Editor store | tabs and active tab | chiama | packages/graphiql-react/src/components/provider.tsx:351 | actions.storeTabs({ activeTabIndex, tabs }) |
| 3 | Editor store | Editor tabs | serialized tabs | scrive | packages/graphiql-react/src/stores/editor.ts:554 | storage.set(STORAGE_KEY.tabs, serializedTabs) |
| 4 | Editor tabs | GraphiQL provider | stored query, variables, headers and tabs | legge | packages/graphiql-react/src/components/provider.tsx:245 | storage.get(STORAGE_KEY.query) |

### Display preferences

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | GraphQL developer, Settings dialog, IDE preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings dialog | a setting changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | IDE preferences | settings kept across visits and tabs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Settings dialog | chosen theme, density or font size | attiva | packages/graphiql-react/src/components/settings-dialog/index.tsx:181 | onChange={setTheme} |
| 2 | Settings dialog | IDE preferences | settings as JSON | scrive | packages/graphiql-react/src/hooks/use-graphiql-settings.ts:83 | localStorage.setItem(SETTINGS_STORAGE_KEY, raw) |
| 3 | IDE preferences | Settings dialog | stored settings | legge | packages/graphiql-react/src/hooks/use-graphiql-settings.ts:27 | localStorage.getItem(SETTINGS_STORAGE_KEY) |

### Operation history

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Execution store, History, Operation history |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Execution store | a run ends |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | History | the run is listed |
| cambio di stato | Operation history | the operation is kept in localStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Execution store | History | end of a run and the active tab | legge | packages/graphiql-plugin-history/src/context.ts:121 | pick('isFetching', 'tabs', 'activeTabIndex', 'storage') |
| 2 | History | Operation history | query, variables, headers and operation name | scrive | packages/graphiql-toolkit/src/storage/query.ts:119 | this.storage.set(this.key |
| 3 | Operation history | History | saved and favourite operations | legge | packages/graphiql-toolkit/src/storage/history.ts:29 | this.history.fetchAll() |

### Operation saving to a collection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | GraphQL developer, Collections, Collection, Editor workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collections | Save, or a click on a saved item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Collection | the operation is saved |
| valore mostrato | Editor workspace | the saved operation is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Collections | Save with a name and a collection | attiva | packages/graphiql-plugin-collections/src/components/save-dialog.tsx:37 | commitSaveDialog |
| 2 | Collections | Collection | collections with the new item | scrive | packages/graphiql-plugin-collections/src/storage/local-storage.ts:39 | localStorage.setItem( |
| 3 | Collection | Collections | stored collections | legge | packages/graphiql-plugin-collections/src/storage/local-storage.ts:17 | localStorage.getItem(storageKey) |
| 4 | Collections | Editor workspace | saved operation opened in a tab | scrive | packages/graphiql-plugin-collections/src/components/collections-panel.tsx:269 | updateActiveTabValues({ |

### Collections export and import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | GraphQL developer, Collections, Collections JSON file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collections | Export or Import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Collections JSON file | the file is downloaded |
| valore mostrato | Collections | imported collections listed, conflicts resolved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Collections | file chosen to import | attiva | packages/graphiql-plugin-collections/src/components/import-dialog.tsx:81 | type="file" |
| 2 | Collections | Collections JSON file | all collections as JSON | scrive | packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31 | a.download = 'graphiql-collections.json' |
| 3 | Collections JSON file | Collections | collections to merge | legge | packages/graphiql-plugin-collections/src/components/import-dialog.tsx:53 | new FileReader() |

### Query building from the schema

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Query builder, Schema store, Editor workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Query builder | a field checkbox |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Editor workspace | the operation text is rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Query builder | field ticked or unticked | attiva | packages/graphiql-plugin-query-builder/src/components/field-row.tsx:111 | onChange={() => onToggle(fullPath)} |
| 2 | Schema store | Query builder | client schema | legge | packages/graphiql-plugin-query-builder/src/components/use-working-document.ts:106 | state.schema |
| 3 | Query builder | Editor workspace | printed operation | scrive | packages/graphiql-plugin-query-builder/src/components/use-working-document.ts:151 | queryEditor.setValue(printed) |

### Language server session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, VS Code GraphQL extension, Message processor, Project cache, Workspace GraphQL project, Language service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | VS Code GraphQL extension | VS Code activates the extension |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | VS Code GraphQL extension | diagnostics, completion and hover in the editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | VS Code GraphQL extension | opens a workspace with a graphql-config file | attiva | packages/vscode-graphql/package.json:46 | workspaceContains:**/.graphqlrc |
| 2 | VS Code GraphQL extension | Message processor | LSP requests over node IPC: open, change, completion, hover | chiama | packages/vscode-graphql/src/extension.ts:121 | new LanguageClient( |
| 3 | Message processor | Project cache | schema of the project | chiama | packages/graphql-language-service-server/src/GraphQLLanguageService.ts:236 | this._graphQLCache.getSchema |
| 4 | Workspace GraphQL project | Project cache | graphql-config, schema and documents | legge | packages/graphql-language-service-server/src/GraphQLCache.ts:98 | loadConfig({ |
| 5 | Message processor | Language service | document, position and schema | chiama | packages/graphql-language-service-server/src/GraphQLLanguageService.ts:249 | return getAutocompleteSuggestions( |
| 6 | Message processor | VS Code GraphQL extension | diagnostics | chiama | packages/graphql-language-service-server/src/startServer.ts:166 | connection.sendNotification( |

### Schema file cache

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Message processor, Project cache, Schema cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Message processor | a project is loaded |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Schema cache folder | the schema is a file that go-to-definition can open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message processor | Project cache | schema of the project | chiama | packages/graphql-language-service-server/src/MessageProcessor.ts:1183 | this._graphQLCache.getSchema(project.name) |
| 2 | Message processor | Schema cache folder | printed schema | scrive | packages/graphql-language-service-server/src/MessageProcessor.ts:1208 | await writeFile(fsPath, schemaText, { |

### Operation execution in VS Code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Execute CodeLens, Execution result panel, Workspace GraphQL project, GraphQL API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Execute CodeLens | Execute Query, Mutation or Subscription |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Execution result panel | the result in a webview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Execute CodeLens | click on Execute Query | attiva | packages/vscode-graphql-execution/src/providers/exec-codelens.ts:43 | Execute ${capitalize |
| 2 | Execute CodeLens | Execution result panel | operation literal | chiama | packages/vscode-graphql-execution/src/providers/exec-codelens.ts:44 | vscode-graphql-execution.contentProvider |
| 3 | Workspace GraphQL project | Execution result panel | endpoints of graphql-config | legge | packages/vscode-graphql-execution/src/providers/exec-content.ts:254 | await loadConfig({ |
| 4 | Execution result panel | GraphQL API | operation and variables over HTTP or graphql-ws | chiama | packages/vscode-graphql-execution/src/helpers/network.ts:166 | urqlClient.query(parsedOperation, variables) |

### Command-line validation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Language server CLI, Workspace GraphQL project, Language service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Language server CLI | graphql-lsp validate |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Language server CLI | diagnostics printed as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Language server CLI | graphql-lsp validate with a file and a schema | attiva | packages/graphql-language-service-cli/src/cli.ts:140 | client(command as string |
| 2 | Workspace GraphQL project | Language server CLI | query file and schema file | legge | packages/graphql-language-service-cli/src/client.ts:177 | fs.readFileSync(schemaPath, 'utf8') |
| 3 | Language server CLI | Language service | query text and schema | chiama | packages/graphql-language-service-cli/src/client.ts:131 | getDiagnostics(queryText, schema) |

### Demo operation run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GraphQL developer, Demo page, E2E test server, Netlify GraphQL function |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Demo page | Run in the demo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | E2E test server | result from the test schema |
| valore mostrato | Netlify GraphQL function | result from the test schema, incremental parts buffered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Demo page | opens the demo, with query and variables in the URL | attiva | packages/graphiql-e2e/src/e2e.ts:25 | new URLSearchParams(location.search) |
| 2 | Demo page | E2E test server | GraphQL over /graphql and /subscriptions on localhost | chiama | packages/graphiql-e2e/src/e2e.ts:75 | return '/graphql'; |
| 3 | Demo page | Netlify GraphQL function | GraphQL over HTTP on the deployed site | chiama | packages/graphiql-e2e/src/e2e.ts:77 | /.netlify/functions/graphql |

### Test schema

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | E2E test server, Netlify GraphQL function |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | E2E test server | the test schema changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Netlify GraphQL function | the deployed demo serves the same schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E2E test server | Netlify GraphQL function | the same test schema and execute function | stessa informazione | functions/graphql.ts:12 | ../packages/graphiql-e2e/test/schema.js |

### Public API queries in the examples

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | GraphiQL Vite example, GraphiQL webpack example, GraphiQL CDN example, Monaco GraphQL Next.js example, NASA Earthdata GraphQL API, Countries GraphQL API, esm.sh |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GraphiQL Vite example | Run |
| controllo dell'interfaccia | GraphiQL webpack example | Run |
| avvio di un processo | GraphiQL CDN example | the page loads |
| controllo dell'interfaccia | Monaco GraphQL Next.js example | Run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiamata | NASA Earthdata GraphQL API | the operation runs |
| chiamata | Countries GraphQL API | the operation runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphiQL Vite example | NASA Earthdata GraphQL API | GraphQL operations | chiama | examples/graphiql-vite/src/App.jsx:6 | graphql.earthdata.nasa.gov |
| 2 | GraphiQL webpack example | Countries GraphQL API | GraphQL operations to the selected server | chiama | examples/graphiql-webpack/src/index.jsx:62 | createTransport({ url: currentUrl }) |
| 3 | GraphiQL CDN example | Countries GraphQL API | GraphQL operations | chiama | examples/graphiql-cdn/index.html:111 | https://countries.trevorblades.com |
| 4 | esm.sh | GraphiQL CDN example | GraphiQL, React and graphql modules | trasferisce | examples/graphiql-cdn/index.html:83 | https://esm.sh/graphiql@6.0.1 |
| 5 | Monaco GraphQL Next.js example | Countries GraphQL API | GraphQL operations | chiama | examples/monaco-graphql-nextjs/src/editor.tsx:30 | url: GRAPHQL_URL |

### GitHub token in the Monaco example

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | GraphQL developer, Monaco GraphQL webpack example, GitHub GraphQL API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Monaco GraphQL webpack example | the GitHub Login button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiamata | GitHub GraphQL API | the schema is returned for the editors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL developer | Monaco GraphQL webpack example | click on GitHub Login (GitHub OAuth via Netlify) | attiva | examples/monaco-graphql-webpack/src/index.ts:308 | authenticator.authenticate( |
| 2 | Monaco GraphQL webpack example | GitHub GraphQL API | introspection with the token as authorization | chiama | examples/monaco-graphql-webpack/src/schema.ts:83 | await fetch(url, { |

### Pull request checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, PR workflow, Cypress suite, Demo page, pkg.pr.new |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | PR workflow | pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Demo page | end-to-end behaviour checked |
| cambio di stato | pkg.pr.new | preview packages installable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | PR workflow | pull request opened or updated | attiva | .github/workflows/pr.yml:3 | pull_request: |
| 2 | PR workflow | Cypress suite | Cypress against the built demo | chiama | .github/workflows/pr.yml:190 | pnpm --filter graphiql-e2e e2e:built |
| 3 | Cypress suite | Demo page | browser actions on localhost:8080 | chiama | packages/graphiql-e2e/cypress.config.ts:17 | baseUrl |
| 4 | PR workflow | pkg.pr.new | built packages of ./packages/* | trasferisce | .github/workflows/pr.yml:221 | pkg-pr-new publish |

### Package and extension release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release workflow, npm registry, GitHub Releases, Visual Studio Marketplace, Open VSX Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflow | push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | npm registry | packages published |
| cambio di stato | Visual Studio Marketplace | extensions published |
| cambio di stato | Open VSX Registry | extensions published |
| cambio di stato | GitHub Releases | .vsix attached |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflow | push to main or a maintenance branch | attiva | .github/workflows/release.yml:6 | - main |
| 2 | Release workflow | npm registry | new package versions | trasferisce | .github/workflows/release.yml:61 | publish-script: pnpm release |
| 3 | Release workflow | GitHub Releases | .vsix files | trasferisce | scripts/release-vscode.mts:93 | 'release', 'upload' |
| 4 | Release workflow | Visual Studio Marketplace | .vsix files | trasferisce | scripts/release-vscode.mts:108 | publishVSIX(path |
| 5 | Release workflow | Open VSX Registry | .vsix files | trasferisce | scripts/release-vscode.mts:118 | ovsxPublish({ |

### Demo site deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Netlify, Demo site build, Demo app, GraphiQL webpack example, GraphiQL IDE |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Netlify | a push the Netlify site builds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Netlify | the demo site is live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Netlify | Demo site build | build command | attiva | netlify.toml:7 | pnpm build-demo |
| 2 | Demo site build | Demo app | build-demo of the e2e app | chiama | package.json:24 | --filter=graphiql-e2e |
| 3 | Demo site build | GraphiQL webpack example | build-demo of the webpack examples | chiama | package.json:24 | --filter=example-graphiql-webpack |
| 4 | Demo app | GraphiQL IDE | index.html and e2e assets copied into packages/graphiql | scrive | packages/graphiql-e2e/scripts/build-demo.mjs:13 | copyFile(`${sourceRoot}index.html` |
| 5 | GraphiQL webpack example | GraphiQL IDE | dist copied into packages/graphiql/webpack | scrive | scripts/stage-demo.mts:20 | await cp(source, destination, { recursive: true }) |
| 6 | GraphiQL IDE | Netlify | the published folder packages/graphiql | trasferisce | netlify.toml:4 | publish = "packages/graphiql" |

### CDN example refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | CDN example update, npm registry, esm.sh, GraphiQL CDN example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CDN example update | every Monday at 10:00 UTC |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GraphiQL CDN example | pull request with new versions and hashes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CDN example update | npm registry | latest dist-tag of each package | chiama | .github/scripts/update-cdn-versions.mjs:41 | await fetch(url) |
| 2 | CDN example update | esm.sh | module files to hash | chiama | .github/scripts/update-cdn-versions.mjs:58 | redirect: 'follow' |
| 3 | CDN example update | GraphiQL CDN example | regenerated index.html | scrive | .github/workflows/update-cdn-example.yml:29 | > examples/graphiql-cdn/index.html |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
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
| npm-package | packages/cm6-graphql | packages/cm6-graphql/package.json |
| npm-package | packages/codemirror-graphql | packages/codemirror-graphql/package.json |
| npm-package | packages/graphiql | packages/graphiql/package.json |
| npm-package | packages/graphiql-e2e | packages/graphiql-e2e/package.json |
| npm-package | packages/graphiql-e2e/test | packages/graphiql-e2e/test/package.json |
| npm-package | packages/graphiql-plugin-code-exporter | packages/graphiql-plugin-code-exporter/package.json |
| npm-package | packages/graphiql-plugin-collections | packages/graphiql-plugin-collections/package.json |
| npm-package | packages/graphiql-plugin-doc-explorer | packages/graphiql-plugin-doc-explorer/package.json |
| npm-package | packages/graphiql-plugin-history | packages/graphiql-plugin-history/package.json |
| npm-package | packages/graphiql-plugin-query-builder | packages/graphiql-plugin-query-builder/package.json |
| npm-package | packages/graphiql-react | packages/graphiql-react/package.json |
| npm-package | packages/graphiql-toolkit | packages/graphiql-toolkit/package.json |
| npm-package | packages/graphql-language-service | packages/graphql-language-service/package.json |
| npm-package | packages/graphql-language-service-cli | packages/graphql-language-service-cli/package.json |
| npm-package | packages/graphql-language-service-server | packages/graphql-language-service-server/package.json |
| npm-package | packages/monaco-graphql | packages/monaco-graphql/package.json |
| npm-package | packages/vscode-graphql | packages/vscode-graphql/package.json |
| npm-package | packages/vscode-graphql-execution | packages/vscode-graphql-execution/package.json |
| npm-package | packages/vscode-graphql-syntax | packages/vscode-graphql-syntax/package.json |
| npm-package | functions | functions/package.json |
| npm-package | examples/cm6-graphql-legacy-parcel | examples/cm6-graphql-legacy-parcel/package.json |
| npm-package | examples/cm6-graphql-parcel | examples/cm6-graphql-parcel/package.json |
| npm-package | examples/graphiql-cdn | examples/graphiql-cdn/package.json |
| npm-package | examples/graphiql-nextjs | examples/graphiql-nextjs/package.json |
| npm-package | examples/graphiql-vite | examples/graphiql-vite/package.json |
| npm-package | examples/graphiql-vite-react-router | examples/graphiql-vite-react-router/package.json |
| npm-package | examples/graphiql-webpack | examples/graphiql-webpack/package.json |
| npm-package | examples/monaco-graphql-nextjs | examples/monaco-graphql-nextjs/package.json |
| npm-package | examples/monaco-graphql-react-vite | examples/monaco-graphql-react-vite/package.json |
| npm-package | examples/monaco-graphql-webpack | examples/monaco-graphql-webpack/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graphiql-monorepo | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, shell, yaml, json | `[{"tool": "node", "version": "24.22.1", "declared_in": ".node-version"}, {"tool": "pnpm", "version": "10.34.5", "declared_in": "package.json:6"}]` | pnpm workspace, turbo, changesets, babel, typescript, vitest, node:test, oxlint, oxfmt, cspell, typedoc, svgo, manypkg, js-green-licenses, wgutils, netlify, github actions | the private root of the pnpm workspace: Turbo scripts that forward to the members, the repository scripts under scripts/ with their node:test specs, and the shared configuration under resources/ |
| cm6-graphql | packages/cm6-graphql | pnpm | packages/cm6-graphql/package.json | pnpm-lock.yaml | typescript, lezer grammar |  | codemirror 6, lezer, @marijn/buildtool, vitest, typescript |  |
| codemirror-graphql | packages/codemirror-graphql | pnpm | packages/codemirror-graphql/package.json | pnpm-lock.yaml | typescript |  | codemirror 5, codemirror 6, vitest, jsdom, typescript |  |
| graphiql-e2e | packages/graphiql-e2e | pnpm | packages/graphiql-e2e/package.json | pnpm-lock.yaml | typescript, javascript, html |  | react, vite, babel-plugin-react-compiler, cypress, cypress-axe, start-server-and-test, concurrently, typescript |  |
| @graphiql/plugin-code-exporter | packages/graphiql-plugin-code-exporter | pnpm | packages/graphiql-plugin-code-exporter/package.json | pnpm-lock.yaml | typescript, css |  | react, vite, graphiql-code-exporter |  |
| @graphiql/plugin-collections | packages/graphiql-plugin-collections | pnpm | packages/graphiql-plugin-collections/package.json | pnpm-lock.yaml | typescript, css, svg |  | react, vite, zustand, zod, vitest, jsdom |  |
| @graphiql/plugin-doc-explorer | packages/graphiql-plugin-doc-explorer | pnpm | packages/graphiql-plugin-doc-explorer/package.json | pnpm-lock.yaml | typescript, css |  | react, vite, zustand, headless ui, storybook, vitest, jsdom |  |
| @graphiql/plugin-history | packages/graphiql-plugin-history | pnpm | packages/graphiql-plugin-history/package.json | pnpm-lock.yaml | typescript, css |  | react, vite, zustand, vitest, jsdom |  |
| @graphiql/plugin-query-builder | packages/graphiql-plugin-query-builder | pnpm | packages/graphiql-plugin-query-builder/package.json | pnpm-lock.yaml | typescript, css |  | react, vite, storybook, vitest, jsdom |  |
| @graphiql/react | packages/graphiql-react | pnpm | packages/graphiql-react/package.json | pnpm-lock.yaml | typescript, css, svg |  | react, zustand, monaco-editor, radix ui, framer-motion, markdown-it, prettier, vite, vite-plugin-svgr, babel-plugin-react-compiler, storybook, vitest, playwright, jsdom |  |
| @graphiql/toolkit | packages/graphiql-toolkit | pnpm | packages/graphiql-toolkit/package.json | pnpm-lock.yaml | typescript |  | tsup, meros, graphql-ws, vitest, jsdom |  |
| graphiql | packages/graphiql | pnpm | packages/graphiql/package.json | pnpm-lock.yaml | typescript, css |  | react, vite, vitest, jsdom |  |
| graphql-language-service-cli | packages/graphql-language-service-cli | pnpm | packages/graphql-language-service-cli/package.json | pnpm-lock.yaml | typescript, javascript |  | yargs, vitest, typescript |  |
| graphql-language-service-server | packages/graphql-language-service-server | pnpm | packages/graphql-language-service-server/package.json | pnpm-lock.yaml | typescript |  | vscode-languageserver, graphql-config, @graphql-tools/load, @babel/parser, vue, svelte, astro compiler, dotenv, vitest, msw |  |
| graphql-language-service | packages/graphql-language-service | pnpm | packages/graphql-language-service/package.json | pnpm-lock.yaml | typescript, graphql |  | graphql, vitest, benchmark |  |
| monaco-graphql | packages/monaco-graphql | pnpm | packages/monaco-graphql/package.json | pnpm-lock.yaml | typescript |  | monaco-editor, web workers, minimatch, vitest |  |
| vscode-graphql-execution | packages/vscode-graphql-execution | pnpm | packages/vscode-graphql-execution/package.json | pnpm-lock.yaml | typescript, javascript | `[{"tool": "vscode", "version": "^1.63.0", "declared_in": "packages/vscode-graphql-execution/package.json:10"}]` | vscode extension api, graphql-config, urql, graphql-ws, node-fetch, esbuild, vsce, ovsx |  |
| vscode-graphql-syntax | packages/vscode-graphql-syntax | pnpm | packages/vscode-graphql-syntax/package.json | pnpm-lock.yaml | json, typescript | `[{"tool": "vscode", "version": "^1.63.0", "declared_in": "packages/vscode-graphql-syntax/package.json:10"}]` | textmate grammars, vscode-textmate, vitest, vsce |  |
| vscode-graphql | packages/vscode-graphql | pnpm | packages/vscode-graphql/package.json | pnpm-lock.yaml | typescript, javascript, json | `[{"tool": "vscode", "version": "^1.63.0", "declared_in": "packages/vscode-graphql/package.json:36"}]` | vscode extension api, vscode-languageclient, esbuild, vsce, ovsx |  |
| netlify-function | functions | pnpm | functions/package.json | pnpm-lock.yaml | typescript |  | netlify functions, graphql-helix, graphql | imports the test schema of packages/graphiql-e2e/test by relative path and the types of @netlify/functions, which no manifest declares |
| test-server | packages/graphiql-e2e/test | pnpm | packages/graphiql-e2e/test/package.json | pnpm-lock.yaml | javascript |  | express, graphql-helix, graphql-ws, ws, graphql |  |
| example-cm6-graphql-legacy-parcel | examples/cm6-graphql-legacy-parcel | pnpm | examples/cm6-graphql-legacy-parcel/package.json |  | typescript, html |  | parcel, codemirror 6, codemirror-graphql | outside the workspace; its README installs it with pnpm --ignore-workspace install |
| example-cm6-graphql-parcel | examples/cm6-graphql-parcel | pnpm | examples/cm6-graphql-parcel/package.json |  | typescript, html |  | parcel, codemirror 6, cm6-graphql | outside the workspace; its README installs it with pnpm --ignore-workspace install |
| example-graphiql-cdn | examples/graphiql-cdn | pnpm | examples/graphiql-cdn/package.json |  | html |  | esm.sh, import maps, react, graphiql | outside the workspace; its packages come from esm.sh through the import map of index.html |
| example-graphiql-nextjs | examples/graphiql-nextjs | npm | examples/graphiql-nextjs/package.json |  | typescript, css | `[{"tool": "node", "version": "^22.0.0 \|\| >=24.0.0", "declared_in": "examples/graphiql-nextjs/package.json"}]` | next.js, react, graphiql, graphql-ws | outside the workspace; its README installs it with npm install |
| example-graphiql-vite-react-router | examples/graphiql-vite-react-router | pnpm | examples/graphiql-vite-react-router/package.json | pnpm-lock.yaml | typescript, css |  | react router, vite, react, graphiql |  |
| example-graphiql-vite | examples/graphiql-vite | pnpm | examples/graphiql-vite/package.json | pnpm-lock.yaml | javascript, html |  | vite, react, graphiql |  |
| example-graphiql-webpack | examples/graphiql-webpack | pnpm | examples/graphiql-webpack/package.json | pnpm-lock.yaml | javascript, css, ejs |  | webpack, babel, react, react-hot-loader, workbox, graphiql |  |
| example-monaco-graphql-nextjs | examples/monaco-graphql-nextjs | pnpm | examples/monaco-graphql-nextjs/package.json | pnpm-lock.yaml | typescript, css | `[{"tool": "node", "version": "^22.0.0 \|\| >=24.0.0", "declared_in": "examples/monaco-graphql-nextjs/package.json"}]` | next.js, react, monaco-editor, monaco-graphql |  |
| example-monaco-graphql-react-vite | examples/monaco-graphql-react-vite | pnpm | examples/monaco-graphql-react-vite/package.json | pnpm-lock.yaml | typescript, css, html |  | vite, react, monaco-editor, monaco-graphql | src/editor.tsx, src/constants.ts and src/globals.css are symbolic links into examples/monaco-graphql-nextjs/src |
| example-monaco-graphql-webpack | examples/monaco-graphql-webpack | pnpm | examples/monaco-graphql-webpack/package.json | pnpm-lock.yaml | typescript, css, ejs |  | webpack, babel, monaco-editor, monaco-graphql, fork-ts-checker |  |

## 7. Edges between modules

| kind | from | to | declared_in | at |
| --- | --- | --- | --- | --- |
| workspace dependency | cm6-graphql | graphql-language-service | packages/cm6-graphql/package.json:25 |  |
| workspace dependency | codemirror-graphql | graphql-language-service | packages/codemirror-graphql/package.json:48 |  |
| workspace dependency | graphiql-e2e | @graphiql/react | packages/graphiql-e2e/package.json:26 |  |
| workspace dependency | graphiql-e2e | @graphiql/toolkit | packages/graphiql-e2e/package.json:27 | packages/graphiql-e2e/src/e2e.ts:5 |
| workspace dependency | graphiql-e2e | graphiql | packages/graphiql-e2e/package.json:28 | packages/graphiql-e2e/src/e2e.ts:8 |
| workspace dependency | @graphiql/plugin-code-exporter | @graphiql/react | packages/graphiql-plugin-code-exporter/package.json:41, packages/graphiql-plugin-code-exporter/package.json:47 |  |
| workspace dependency | @graphiql/plugin-collections | @graphiql/react | packages/graphiql-plugin-collections/package.json:45, packages/graphiql-plugin-collections/package.json:51 |  |
| workspace dependency | @graphiql/plugin-doc-explorer | @graphiql/react | packages/graphiql-plugin-doc-explorer/package.json:43, packages/graphiql-plugin-doc-explorer/package.json:55 |  |
| workspace dependency | @graphiql/plugin-history | @graphiql/react | packages/graphiql-plugin-history/package.json:40, packages/graphiql-plugin-history/package.json:52 |  |
| workspace dependency | @graphiql/plugin-history | @graphiql/toolkit | packages/graphiql-plugin-history/package.json:45 |  |
| workspace dependency | @graphiql/plugin-query-builder | @graphiql/react | packages/graphiql-plugin-query-builder/package.json:44, packages/graphiql-plugin-query-builder/package.json:54 |  |
| workspace dependency | @graphiql/react | @graphiql/toolkit | packages/graphiql-react/package.json:55 |  |
| workspace dependency | @graphiql/react | graphql-language-service | packages/graphiql-react/package.json:63 |  |
| workspace dependency | @graphiql/react | monaco-graphql | packages/graphiql-react/package.json:67 | packages/graphiql-react/src/stores/monaco.ts:85 |
| workspace dependency | graphiql | @graphiql/plugin-collections | packages/graphiql/package.json:46 | packages/graphiql/src/GraphiQL.tsx:54 |
| workspace dependency | graphiql | @graphiql/plugin-doc-explorer | packages/graphiql/package.json:47 | packages/graphiql/src/GraphiQL.tsx:51 |
| workspace dependency | graphiql | @graphiql/plugin-history | packages/graphiql/package.json:48 | packages/graphiql/src/GraphiQL.tsx:48 |
| workspace dependency | graphiql | @graphiql/plugin-query-builder | packages/graphiql/package.json:49 | packages/graphiql/src/GraphiQL.tsx:53 |
| workspace dependency | graphiql | @graphiql/react | packages/graphiql/package.json:50 | packages/graphiql/src/GraphiQL.tsx:46 |
| workspace dev dependency | graphiql | @graphiql/toolkit | packages/graphiql/package.json:61 | packages/graphiql/src/GraphiQL.tsx:47 |
| workspace dependency | graphql-language-service-cli | graphql-language-service | packages/graphql-language-service-cli/package.json:43 |  |
| workspace dependency | graphql-language-service-cli | graphql-language-service-server | packages/graphql-language-service-cli/package.json:44 | packages/graphql-language-service-cli/src/cli.ts:15 |
| workspace dependency | graphql-language-service-server | graphql-language-service | packages/graphql-language-service-server/package.json:57 | packages/graphql-language-service-server/src/GraphQLLanguageService.ts:50 |
| workspace dependency | monaco-graphql | graphql-language-service | packages/monaco-graphql/package.json:77 | packages/monaco-graphql/src/LanguageService.ts:32 |
| workspace dependency, bundled by esbuild | vscode-graphql | graphql-language-service-server | packages/vscode-graphql/package.json:192 | packages/vscode-graphql/src/serverIpc/index.ts:4 |
| workspace dependency | example-graphiql-vite-react-router | @graphiql/plugin-collections | examples/graphiql-vite-react-router/package.json:14 |  |
| workspace dependency | example-graphiql-vite-react-router | @graphiql/plugin-history | examples/graphiql-vite-react-router/package.json:15 |  |
| workspace dependency | example-graphiql-vite-react-router | @graphiql/plugin-query-builder | examples/graphiql-vite-react-router/package.json:16 |  |
| workspace dependency | example-graphiql-vite-react-router | @graphiql/react | examples/graphiql-vite-react-router/package.json:17 |  |
| workspace dependency | example-graphiql-vite-react-router | @graphiql/toolkit | examples/graphiql-vite-react-router/package.json:18 |  |
| workspace dependency | example-graphiql-vite-react-router | graphiql | examples/graphiql-vite-react-router/package.json:22 |  |
| workspace dependency | example-graphiql-vite | @graphiql/toolkit | examples/graphiql-vite/package.json:6 | examples/graphiql-vite/src/App.jsx:2 |
| workspace dependency | example-graphiql-vite | graphiql | examples/graphiql-vite/package.json:7 |  |
| workspace dependency | example-graphiql-webpack | @graphiql/plugin-code-exporter | examples/graphiql-webpack/package.json:13 |  |
| workspace dependency | example-graphiql-webpack | @graphiql/react | examples/graphiql-webpack/package.json:14 | examples/graphiql-webpack/src/index.jsx:8 |
| workspace dependency | example-graphiql-webpack | @graphiql/toolkit | examples/graphiql-webpack/package.json:15 | examples/graphiql-webpack/src/index.jsx:7 |
| workspace dependency | example-graphiql-webpack | graphiql | examples/graphiql-webpack/package.json:16 | examples/graphiql-webpack/src/index.jsx:4 |
| workspace dependency | example-monaco-graphql-nextjs | @graphiql/toolkit | examples/monaco-graphql-nextjs/package.json:16 | examples/monaco-graphql-nextjs/src/editor.tsx:11 |
| workspace dependency | example-monaco-graphql-nextjs | monaco-graphql | examples/monaco-graphql-nextjs/package.json:20 |  |
| workspace dependency | example-monaco-graphql-react-vite | @graphiql/toolkit | examples/monaco-graphql-react-vite/package.json:6 |  |
| workspace dependency | example-monaco-graphql-react-vite | graphql-language-service | examples/monaco-graphql-react-vite/package.json:8 |  |
| workspace dependency | example-monaco-graphql-react-vite | monaco-graphql | examples/monaco-graphql-react-vite/package.json:11 |  |
| workspace dependency | example-monaco-graphql-webpack | graphql-language-service | examples/monaco-graphql-webpack/package.json:14 |  |
| workspace dependency | example-monaco-graphql-webpack | monaco-graphql | examples/monaco-graphql-webpack/package.json:18 |  |
| relative source import, undeclared | netlify-function | test-server |  | functions/graphql.ts:12 |
| symbolic links to source files | example-monaco-graphql-react-vite | example-monaco-graphql-nextjs |  | examples/monaco-graphql-react-vite/src/editor.tsx |
| build output copied into the module's folder | graphiql-e2e | graphiql | packages/graphiql-e2e/package.json:10 | packages/graphiql-e2e/scripts/build-demo.mjs:13 |
| build output copied into the module's folder | example-graphiql-webpack | graphiql | examples/graphiql-webpack/package.json:9 | scripts/stage-demo.mts:20 |
| build output copied into the module's folder | example-monaco-graphql-webpack | graphiql | examples/monaco-graphql-webpack/package.json:10 | scripts/stage-demo.mts:20 |

## 8. External services and projects

| name | type | declared_in | used_by | note | registry |
| --- | --- | --- | --- | --- | --- |
| GraphQL API | servizio o API |  | packages/graphiql-toolkit/src/create-fetcher/lib.ts:194, packages/graphiql-toolkit/src/create-transport/createTransport.ts:350, packages/graphiql-toolkit/src/create-transport/createTransport.ts:422, packages/vscode-graphql-execution/src/helpers/network.ts:76, packages/graphql-language-service-server/src/GraphQLCache.ts:635 | whatever endpoint the host page passes to createTransport, or graphql-config names; nothing in the libraries fixes an address |  |
| Countries GraphQL API | servizio o API | examples/graphiql-webpack/src/index.jsx:13, examples/graphiql-cdn/index.html:111, examples/monaco-graphql-nextjs/src/constants.ts:8 | examples/graphiql-webpack/src/index.jsx:62, examples/graphiql-cdn/index.html:111, examples/monaco-graphql-nextjs/src/editor.tsx:30 |  |  |
| NASA Earthdata GraphQL API | servizio o API | examples/graphiql-vite/src/App.jsx:6, examples/graphiql-nextjs/src/app/graphiql.tsx:11, examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx:16 | examples/graphiql-vite/src/App.jsx:5, examples/graphiql-nextjs/src/app/graphiql.tsx:9, examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx:15 |  |  |
| GitHub GraphQL API | servizio o API | examples/monaco-graphql-webpack/src/schema.ts:11 | examples/monaco-graphql-webpack/src/schema.ts:83, examples/monaco-graphql-webpack/src/index.ts:158 |  | github |
| SpaceX GraphQL API | servizio o API | examples/monaco-graphql-webpack/src/schema.ts:24 | examples/monaco-graphql-webpack/src/schema.ts:83 |  |  |
| esm.sh | servizio o API | examples/graphiql-cdn/index.html:76 | examples/graphiql-cdn/index.html:83, .github/scripts/update-cdn-versions.mjs:58, packages/graphiql-react/src/setup-workers/esm.sh.ts |  |  |
| npm registry | servizio o API | .changeset/config.json, .npmrc | package.json:45, .github/scripts/update-cdn-versions.mjs:41 |  |  |
| Netlify | servizio o API | netlify.toml:4, netlify.toml:7 | functions/graphql.ts:137, packages/graphiql-e2e/src/e2e.ts:77, examples/monaco-graphql-webpack/src/index.ts:307 |  | netlify |
| Github Actions | servizio o API | .github/workflows/pr.yml, .github/workflows/release.yml, .github/workflows/pr-graphql-compat-check.yml, .github/workflows/update-cdn-example.yml | .github/actions/turbo-cache/action.yml |  | github.actions |
| GitHub Releases | servizio o API | .github/workflows/release.yml:79 | scripts/release-vscode.mts:93 |  | github |
| Visual Studio Marketplace | servizio o API | .github/workflows/release.yml:99 | scripts/release-vscode.mts:108 |  |  |
| Open VSX Registry | servizio o API | .github/workflows/release.yml:101 | scripts/release-vscode.mts:118 |  |  |
| pkg.pr.new | servizio o API | .github/workflows/pr.yml:221 | .github/workflows/pr.yml:221 |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | static | literal | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | test-server | POST | /graphql | packages/graphiql-e2e/test/e2e-server.js::handler | packages/graphiql-e2e/test/e2e-server.js:55 |  |  |  |
|  | test-server | GET | /graphql | packages/graphiql-e2e/test/e2e-server.js::handler | packages/graphiql-e2e/test/e2e-server.js:56 |  |  |  |
| static | test-server | GET | /resources/* |  | packages/graphiql-e2e/test/e2e-server.js:67 | packages/graphiql/resources |  |  |
| static | test-server | GET | /* |  | packages/graphiql-e2e/test/e2e-server.js:72 | packages/graphiql-e2e | express.static | only with GRAPHIQL_E2E_TARGET=built: serves packages/graphiql-e2e/dist, which the build writes |
| redirect | test-server | GET | / |  | packages/graphiql-e2e/test/e2e-server.js:74 |  |  | only with GRAPHIQL_E2E_TARGET=source: redirects to the Vite dev server on port 5173 |
| websocket | test-server | GET | /subscriptions | packages/graphiql-e2e/test/e2e-server.js::useServer | packages/graphiql-e2e/test/e2e-server.js:96 |  |  |  |
|  | netlify-function | POST | /.netlify/functions/graphql | functions/graphql.ts::handleRequest | functions/graphql.ts:137 |  | handler | the path comes from the function's file name under the functions folder; GET and OPTIONS are answered by the same handler |
|  | graphql-language-service-server | RPC | initialize | packages/graphql-language-service-server/src/MessageProcessor.ts::handleInitializeRequest | packages/graphql-language-service-server/src/startServer.ts:250 |  | InitializeRequest |  |
|  | graphql-language-service-server | RPC | textDocument/didOpen | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidOpenOrSaveNotification | packages/graphql-language-service-server/src/startServer.ts:213 |  | DidOpenTextDocumentNotification |  |
|  | graphql-language-service-server | RPC | textDocument/didSave | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidOpenOrSaveNotification | packages/graphql-language-service-server/src/startServer.ts:221 |  | DidSaveTextDocumentNotification |  |
|  | graphql-language-service-server | RPC | textDocument/didChange | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidChangeNotification | packages/graphql-language-service-server/src/startServer.ts:229 |  | DidChangeTextDocumentNotification |  |
|  | graphql-language-service-server | RPC | textDocument/didClose | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidCloseNotification | packages/graphql-language-service-server/src/startServer.ts:237 |  | DidCloseTextDocumentNotification |  |
|  | graphql-language-service-server | RPC | shutdown | packages/graphql-language-service-server/src/MessageProcessor.ts::handleShutdownRequest | packages/graphql-language-service-server/src/startServer.ts:240 |  | ShutdownRequest |  |
|  | graphql-language-service-server | RPC | exit | packages/graphql-language-service-server/src/MessageProcessor.ts::handleExitNotification | packages/graphql-language-service-server/src/startServer.ts:243 |  | ExitNotification |  |
|  | graphql-language-service-server | RPC | $/cancelRequest |  | packages/graphql-language-service-server/src/startServer.ts:248 |  | $/cancelRequest |  |
|  | graphql-language-service-server | RPC | textDocument/completion | packages/graphql-language-service-server/src/MessageProcessor.ts::handleCompletionRequest | packages/graphql-language-service-server/src/startServer.ts:258 |  | CompletionRequest |  |
|  | graphql-language-service-server | RPC | completionItem/resolve |  | packages/graphql-language-service-server/src/startServer.ts:262 |  | CompletionResolveRequest |  |
|  | graphql-language-service-server | RPC | textDocument/definition | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDefinitionRequest | packages/graphql-language-service-server/src/startServer.ts:264 |  | DefinitionRequest |  |
|  | graphql-language-service-server | RPC | textDocument/hover | packages/graphql-language-service-server/src/MessageProcessor.ts::handleHoverRequest | packages/graphql-language-service-server/src/startServer.ts:268 |  | HoverRequest |  |
|  | graphql-language-service-server | RPC | workspace/didChangeWatchedFiles | packages/graphql-language-service-server/src/MessageProcessor.ts::handleWatchedFilesChangedNotification | packages/graphql-language-service-server/src/startServer.ts:272 |  | DidChangeWatchedFilesNotification |  |
|  | graphql-language-service-server | RPC | textDocument/documentSymbol | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDocumentSymbolRequest | packages/graphql-language-service-server/src/startServer.ts:276 |  | DocumentSymbolRequest |  |
|  | graphql-language-service-server | RPC | workspace/symbol | packages/graphql-language-service-server/src/MessageProcessor.ts::handleWorkspaceSymbolRequest | packages/graphql-language-service-server/src/startServer.ts:280 |  | WorkspaceSymbolRequest |  |
|  | graphql-language-service-server | RPC | workspace/didChangeConfiguration | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidChangeConfiguration | packages/graphql-language-service-server/src/startServer.ts:284 |  | DidChangeConfigurationNotification |  |
| page | example-graphiql-nextjs | GET | / | examples/graphiql-nextjs/src/app/graphiql.tsx::GraphiQLPage | examples/graphiql-nextjs/src/app/page.ts:3 |  | GraphiQLPage |  |
| page | example-monaco-graphql-nextjs | GET | / | examples/monaco-graphql-nextjs/src/app/page.tsx::Page | examples/monaco-graphql-nextjs/src/app/page.tsx:49 |  | Page |  |
| page | example-graphiql-vite-react-router | GET | / | examples/graphiql-vite-react-router/app/routes/_index/route.ts::Route | examples/graphiql-vite-react-router/app/routes/_index/route.ts:20 |  | Route |  |

### page

| module | template | route | title | rendered_by |
| --- | --- | --- | --- | --- |
| graphiql-e2e | packages/graphiql-e2e/index.html | / | GraphiQL | packages/graphiql-e2e/src/e2e.ts::App |
| example-graphiql-vite | examples/graphiql-vite/index.html | / | GraphiQL Vite Example | examples/graphiql-vite/src/index.jsx |
| example-graphiql-webpack | examples/graphiql-webpack/index.html.ejs | / |  | examples/graphiql-webpack/src/index.jsx |
| example-graphiql-cdn | examples/graphiql-cdn/index.html | / | GraphiQL 6 with React 19 |  |
| example-graphiql-nextjs | examples/graphiql-nextjs/src/app/page.ts | / | GraphiQL Next.js Example | examples/graphiql-nextjs/src/app/graphiql.tsx::GraphiQLPage |
| example-graphiql-vite-react-router | examples/graphiql-vite-react-router/app/routes/_index/route.ts | / |  | examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx |
| example-monaco-graphql-nextjs | examples/monaco-graphql-nextjs/src/app/page.tsx | / | Monaco Next.js Example | examples/monaco-graphql-nextjs/src/app/page.tsx::Page |
| example-monaco-graphql-react-vite | examples/monaco-graphql-react-vite/index.html | / | Monaco React Vite Example | examples/monaco-graphql-react-vite/src/index.tsx |
| example-monaco-graphql-webpack | examples/monaco-graphql-webpack/src/index.html.ejs | / |  | examples/monaco-graphql-webpack/src/index.ts::render |
| example-cm6-graphql-parcel | examples/cm6-graphql-parcel/src/index.html | / | Code Mirror 6 GraphQL Editor Example | examples/cm6-graphql-parcel/src/index.ts |
| example-cm6-graphql-legacy-parcel | examples/cm6-graphql-legacy-parcel/src/index.html | / |  | examples/cm6-graphql-legacy-parcel/src/index.ts |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Run | packages/graphiql-react/src/components/execute-button/index.tsx | packages/graphiql-react/src/components/execute-button/index.tsx:138 | run of the active operation through the transport |
| Save to collection | packages/graphiql-plugin-collections/src/components/save-dialog.tsx | packages/graphiql-plugin-collections/src/components/save-dialog.tsx:37 | writes graphiql:collections |
| Export collections | packages/graphiql-plugin-collections/src/components/export-dialog.tsx | packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31 | downloads graphiql-collections.json |
| Import collections | packages/graphiql-plugin-collections/src/components/import-dialog.tsx | packages/graphiql-plugin-collections/src/components/import-dialog.tsx:81 | reads a JSON file of collections |
| Theme | packages/graphiql-react/src/components/settings-dialog/index.tsx | packages/graphiql-react/src/components/settings-dialog/index.tsx:181 | writes graphiql:settings |
| Query builder field | packages/graphiql-plugin-query-builder/src/components/field-row.tsx | packages/graphiql-plugin-query-builder/src/components/field-row.tsx:111 | rewrites the operation in the editor |
| Execute Query | packages/vscode-graphql-execution/src/providers/exec-codelens.ts | packages/vscode-graphql-execution/src/providers/exec-codelens.ts:43 | command vscode-graphql-execution.contentProvider |
| GraphQL: Restart | packages/vscode-graphql/src/extension.ts | packages/vscode-graphql/src/extension.ts:141 | command vscode-graphql.restart restarts the language client and server |
| GitHub Login | examples/monaco-graphql-webpack/src/index.ts | examples/monaco-graphql-webpack/src/index.ts:308 | authenticates with GitHub OAuth via Netlify and stores the token in localStorage ghapi |

### main

| module | symbol | how |
| --- | --- | --- |
| test-server | packages/graphiql-e2e/test/e2e-server.js | node test/e2e-server with GRAPHIQL_E2E_TARGET and PORT (package.json scripts server:source and server:built) |
| netlify-function | functions/graphql.ts::handler | Netlify runs the exported handler per request |
| graphql-language-service-cli | packages/graphql-language-service-cli/bin/graphql.js | the graphql-lsp bin; requires ../dist/cli, the build output of src/cli.ts |
| vscode-graphql | packages/vscode-graphql/src/extension.ts::activate | VS Code calls activate on the activation events; the server runs from out/serverIpc/index.js or out/serverStdio/index.js |
| vscode-graphql | packages/vscode-graphql/src/serverIpc/index.ts::start | the language server process VS Code starts with node IPC |
| vscode-graphql-execution | packages/vscode-graphql-execution/src/extension.ts::activate | VS Code calls activate |
| monaco-graphql | packages/monaco-graphql/src/graphql.worker.ts | the web worker the host page creates through MonacoEnvironment.getWorker |
| graphiql-e2e | packages/graphiql-e2e/src/e2e.ts::App | the module script of index.html |

### event

| module | from | what | at | handler |
| --- | --- | --- | --- | --- |
| vscode-graphql | VS Code | workspaceContains:**/.graphqlrc and other graphql-config files | packages/vscode-graphql/package.json:46 | packages/vscode-graphql/src/extension.ts::activate |
| graphql-language-service-server | Language server | publishDiagnostics | packages/graphql-language-service-server/src/startServer.ts:166 | packages/graphql-language-service-server/src/startServer.ts::reportDiagnostics |

### scheduled

| module | cron | at | runs |
| --- | --- | --- | --- |
| graphiql-monorepo | 0 10 * * 1 | .github/workflows/update-cdn-example.yml:6 | node .github/scripts/update-cdn-versions.mjs > examples/graphiql-cdn/index.html, then a pull request |

### test

| module | runner | at | files | pattern | configured_in | note |
| --- | --- | --- | --- | --- | --- | --- |
| graphiql-monorepo | node:test | scripts/ci-workflows.spec.mts | 8 | scripts/*.spec.mts | package.json:51 |  |
| cm6-graphql | vitest | packages/cm6-graphql/__tests__/test.spec.ts | 1 |  | packages/cm6-graphql/package.json:14 |  |
| codemirror-graphql | vitest | packages/codemirror-graphql/src/__tests__/hint.test.ts | 8 |  | packages/codemirror-graphql/vitest.config.mts |  |
| graphiql-e2e | cypress | packages/graphiql-e2e/cypress/e2e/init.cy.ts | 19 | cypress/e2e/*.cy.ts | packages/graphiql-e2e/cypress.config.ts |  |
| @graphiql/plugin-collections | vitest | packages/graphiql-plugin-collections/src/store.test.ts | 9 |  | packages/graphiql-plugin-collections/vitest.config.mts |  |
| @graphiql/plugin-doc-explorer | vitest | packages/graphiql-plugin-doc-explorer/src/components/__tests__/doc-explorer.spec.tsx | 7 |  | packages/graphiql-plugin-doc-explorer/vitest.config.mts |  |
| @graphiql/plugin-history | vitest | packages/graphiql-plugin-history/src/__tests__/components.spec.tsx | 1 |  | packages/graphiql-plugin-history/vitest.config.mts |  |
| @graphiql/plugin-query-builder | vitest | packages/graphiql-plugin-query-builder/src/components/__tests__/arg-input-list-input-object.spec.tsx | 32 |  | packages/graphiql-plugin-query-builder/vitest.config.mts |  |
| @graphiql/react | vitest | packages/graphiql-react/src/stores/execution.spec.ts | 34 |  | packages/graphiql-react/vitest.config.mts | project unit in jsdom, with --typecheck for types.test-d.ts |
| @graphiql/react | vitest | packages/graphiql-react/src/components/button/button.stories.tsx | 22 | the stories of .storybook/main.ts | packages/graphiql-react/vitest.config.mts | project storybook: the stories run in headless Chromium through @vitest/browser-playwright |
| @graphiql/toolkit | vitest | packages/graphiql-toolkit/src/create-transport/__tests__/createTransport.spec.ts | 10 |  | packages/graphiql-toolkit/vitest.config.mts |  |
| graphiql | vitest | packages/graphiql/src/GraphiQL.spec.tsx | 1 |  | packages/graphiql/vitest.config.mts |  |
| graphql-language-service-cli | vitest | packages/graphql-language-service-cli/src/__tests__/client.test.ts | 2 |  | packages/graphql-language-service-cli/vitest.config.mts |  |
| graphql-language-service-server | vitest | packages/graphql-language-service-server/src/__tests__/GraphQLCache.test.ts | 11 |  | packages/graphql-language-service-server/vitest.config.mts |  |
| graphql-language-service | vitest | packages/graphql-language-service/src/interface/__tests__/getAutocompleteSuggestions.test.ts | 14 |  | packages/graphql-language-service/vitest.config.mts |  |
| monaco-graphql | vitest | packages/monaco-graphql/__tests__/GraphQLWorker.test.ts | 3 |  | packages/monaco-graphql/vitest.config.mts |  |
| vscode-graphql-syntax | vitest | packages/vscode-graphql-syntax/tests/graphql-grammar.spec.ts | 7 |  | packages/vscode-graphql-syntax/vitest.config.mts |  |

## 10. Routes and their callers

| module | method | path | caller | handler | note |
| --- | --- | --- | --- | --- | --- |
| test-server | POST | /graphql | packages/graphiql-e2e/src/e2e.ts:75 | packages/graphiql-e2e/test/e2e-server.js::handler | through createTransport; in --mode source the Vite dev server forwards /graphql to port 8080 (packages/graphiql-e2e/vite.config.mts:73) |
| test-server | GET | /graphql | packages/graphiql-e2e/package.json:21 | packages/graphiql-e2e/test/e2e-server.js::handler | start-server-and-test waits on http-get://localhost:8080/graphql?query={test { id }} |
| test-server | GET | /subscriptions | packages/graphiql-e2e/src/e2e.ts:95 | packages/graphiql-e2e/test/e2e-server.js::useServer | graphql-ws client; Vite forwards it with ws: true (packages/graphiql-e2e/vite.config.mts:75) |
| test-server | GET | /* | packages/graphiql-e2e/cypress.config.ts:17 |  | Cypress opens the built demo on port 8080 when GRAPHIQL_E2E_TARGET=built |
| netlify-function | POST | /.netlify/functions/graphql | packages/graphiql-e2e/src/e2e.ts:77 | functions/graphql.ts::handleRequest | used when the page is not on localhost or 127.0.0.1 |
| graphql-language-service-server | RPC | initialize | packages/vscode-graphql/src/extension.ts:121 | packages/graphql-language-service-server/src/MessageProcessor.ts::handleInitializeRequest | vscode-languageclient sends the standard LSP messages; the other RPC routes have the same caller |
| graphql-language-service-server | RPC | textDocument/completion | packages/vscode-graphql/src/extension.ts:121 | packages/graphql-language-service-server/src/MessageProcessor.ts::handleCompletionRequest |  |
| graphql-language-service-server | RPC | textDocument/didOpen | packages/vscode-graphql/src/extension.ts:121 | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDidOpenOrSaveNotification |  |
| graphql-language-service-server | RPC | textDocument/hover | packages/vscode-graphql/src/extension.ts:121 | packages/graphql-language-service-server/src/MessageProcessor.ts::handleHoverRequest |  |
| graphql-language-service-server | RPC | textDocument/definition | packages/vscode-graphql/src/extension.ts:121 | packages/graphql-language-service-server/src/MessageProcessor.ts::handleDefinitionRequest |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| GraphQL API | POST or GET of an operation (simple HTTP transport) | packages/graphiql-toolkit/src/create-fetcher/lib.ts:194 |
| GraphQL API | multipart request for @defer and @stream | packages/graphiql-toolkit/src/create-fetcher/lib.ts:348 |
| GraphQL API | OPTIONS request that discovers the supported methods from Allow | packages/graphiql-toolkit/src/create-transport/createTransport.ts:350 |
| GraphQL API | subscription through the subscription client (graphql-ws or graphql-sse) | packages/graphiql-toolkit/src/create-transport/createTransport.ts:422 |
| GraphQL API | graphql-config loads the project's schema, from files or from an introspected URL | packages/graphql-language-service-server/src/GraphQLCache.ts:635 |
| GraphQL API | urql query or mutation to the endpoint of graphql-config | packages/vscode-graphql-execution/src/helpers/network.ts:166 |
| NASA Earthdata GraphQL API | createTransport for GraphiQL | examples/graphiql-vite/src/App.jsx:5 |
| NASA Earthdata GraphQL API | createTransport for GraphiQL | examples/graphiql-nextjs/src/app/graphiql.tsx:9 |
| NASA Earthdata GraphQL API | createTransport for GraphiQL | examples/graphiql-vite-react-router/app/routes/_index/graphiql.client.tsx:15 |
| Countries GraphQL API | createTransport to the selected server, the Countries API by default | examples/graphiql-webpack/src/index.jsx:62 |
| Countries GraphQL API | createTransport for GraphiQL | examples/graphiql-cdn/index.html:111 |
| Countries GraphQL API | createTransport for introspection and operations | examples/monaco-graphql-nextjs/src/editor.tsx:29 |
| GitHub GraphQL API | introspection with the token as authorization header | examples/monaco-graphql-webpack/src/schema.ts:83 |
| GitHub GraphQL API | operation of the editor to the selected schema URL | examples/monaco-graphql-webpack/src/index.ts:158 |
| npm registry | version of a dist-tag | .github/scripts/update-cdn-versions.mjs:41 |
| esm.sh | module files whose integrity hashes go into the import map | .github/scripts/update-cdn-versions.mjs:58 |
| GitHub Releases | gh release upload of a .vsix | scripts/release-vscode.mts:93 |
| Visual Studio Marketplace | publishVSIX | scripts/release-vscode.mts:108 |
| Open VSX Registry | ovsx publish | scripts/release-vscode.mts:118 |
| pkg.pr.new | canary packages of ./packages/* | .github/workflows/pr.yml:221 |
| npm registry | changeset publish | package.json:45 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- |
| localStorage/graphiql:tabState | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:55 | entità | packages/graphiql-react/src/stores/editor.ts:554 | packages/graphiql-react/src/utility/tabs.ts:101, packages/graphiql-react/src/utility/tabs.ts:304 |  |
| localStorage/graphiql:query | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:53 | entità | packages/graphiql-react/src/components/operation-editor.tsx:327, packages/graphiql-react/src/stores/editor.ts:647 | packages/graphiql-react/src/components/provider.tsx:245 |  |
| localStorage/graphiql:variables | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:54 | entità | packages/graphiql-react/src/stores/editor.ts:648 | packages/graphiql-react/src/components/provider.tsx:247 |  |
| localStorage/graphiql:headers | browser localStorage, through StorageAPI; kept only when header persistence is on | packages/graphiql-react/src/constants.ts:51 | entità | packages/graphiql-react/src/stores/editor.ts:549, packages/graphiql-react/src/stores/editor.ts:650 | packages/graphiql-react/src/components/provider.tsx:248 |  |
| localStorage/graphiql:shouldPersistHeaders | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:56 | entità | packages/graphiql-react/src/stores/editor.ts:559 | packages/graphiql-react/src/components/provider.tsx:262 |  |
| localStorage/graphiql:theme | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:57 | entità | packages/graphiql-react/src/stores/theme.ts:58 | packages/graphiql-react/src/components/provider.tsx:217 |  |
| localStorage/graphiql:visiblePlugin | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:52 | entità | packages/graphiql-react/src/stores/plugin.ts:126 | packages/graphiql-react/src/components/provider.tsx:203 |  |
| localStorage/graphiql:responseView | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:58 | entità | packages/graphiql-react/src/stores/execution.ts:324 | packages/graphiql-react/src/components/provider.tsx:233 |  |
| localStorage/graphiql:transportUpgradeBannerDismissed | browser localStorage, through StorageAPI | packages/graphiql-react/src/constants.ts:59 | entità | packages/graphiql-react/src/stores/execution.ts:329 | packages/graphiql-react/src/components/provider.tsx:330 |  |
| localStorage/graphiql:settings | browser localStorage, raw | packages/graphiql-react/src/hooks/use-graphiql-settings.ts:17 | entità | packages/graphiql-react/src/hooks/use-graphiql-settings.ts:83 | packages/graphiql-react/src/hooks/use-graphiql-settings.ts:27 |  |
| localStorage/graphiql:docExplorerFlex | browser localStorage, through StorageAPI: size of a pane | packages/graphiql/src/GraphiQL.tsx:300 | entità | packages/graphiql-react/src/utility/resize.ts:154 | packages/graphiql-react/src/utility/resize.ts:62 | editorFlex (packages/graphiql/src/GraphiQL.tsx:308) and secondaryEditorFlex (packages/graphiql/src/GraphiQL.tsx:329) go through the same lines |
| localStorage/graphiql:queries | browser localStorage, through StorageAPI: operation history | packages/graphiql-toolkit/src/storage/history.ts:22 | entità | packages/graphiql-toolkit/src/storage/query.ts:119 | packages/graphiql-toolkit/src/storage/query.ts:88 |  |
| localStorage/graphiql:favorites | browser localStorage, through StorageAPI: favourite operations | packages/graphiql-toolkit/src/storage/history.ts:27 | entità | packages/graphiql-toolkit/src/storage/query.ts:119 | packages/graphiql-toolkit/src/storage/query.ts:88 |  |
| localStorage/graphiql:collections | browser localStorage, raw, versioned JSON | packages/graphiql-plugin-collections/src/storage/local-storage.ts:3 | entità | packages/graphiql-plugin-collections/src/storage/local-storage.ts:39 | packages/graphiql-plugin-collections/src/storage/local-storage.ts:17 |  |
| localStorage/graphiql:collections:tab-links | browser localStorage, raw | packages/graphiql-plugin-collections/src/storage/tab-links.ts:10 | entità | packages/graphiql-plugin-collections/src/storage/tab-links.ts:45 | packages/graphiql-plugin-collections/src/storage/tab-links.ts:23 |  |
| localStorage/ghapi | browser localStorage of the Monaco webpack example: a GitHub OAuth token | examples/monaco-graphql-webpack/src/schema.ts:14 | entità | examples/monaco-graphql-webpack/src/schema.ts:69 | examples/monaco-graphql-webpack/src/schema.ts:12 |  |
| file/graphiql-collections.json | file downloaded by the browser and chosen again to import | packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31 | filesystem | packages/graphiql-plugin-collections/src/components/export-dialog.tsx:31 | packages/graphiql-plugin-collections/src/components/import-dialog.tsx:53 |  |
| fs/<tmpdir>/graphql-language-service | folder of schema files the language server writes per project | packages/graphql-language-service-server/src/MessageProcessor.ts:137 | filesystem | packages/graphql-language-service-server/src/MessageProcessor.ts:1208 |  |  |
| fs/examples/graphiql-cdn/index.html | committed page regenerated by the scheduled workflow | .github/workflows/update-cdn-example.yml:29 | filesystem | .github/workflows/update-cdn-example.yml:29 | examples/graphiql-cdn/package.json:8 |  |
| fs/packages/graphiql (demo site) | git-ignored build outputs (index.html, e2e/, webpack/, monaco/, typedoc/) that Netlify publishes | netlify.toml:4 | filesystem | packages/graphiql-e2e/scripts/build-demo.mjs:13, scripts/stage-demo.mts:20, typedoc.json:18 | netlify.toml:4 |  |

## 13. Configuration

| declared_in | key | reads | default | note | secret |
| --- | --- | --- | --- | --- | --- |
| packages/graphiql-e2e/package.json:13, packages/graphiql-e2e/package.json:14, packages/graphiql-e2e/package.json:16 | GRAPHIQL_E2E_TARGET | packages/graphiql-e2e/test/e2e-server.js:58, packages/graphiql-e2e/cypress.config.ts:5 |  |  |  |
| packages/graphiql-e2e/package.json:13 | PORT | packages/graphiql-e2e/test/e2e-server.js:82 | 3100 |  |  |
| packages/graphiql-e2e/package.json:19 | CYPRESS_A11Y_UPDATE_BASELINE | packages/graphiql-e2e/cypress.config.ts:20 |  |  |  |
| .github/workflows/pr-graphql-compat-check.yml:70 | CYPRESS_excludeSpecPattern |  |  |  |  |
| examples/graphiql-webpack/package.json:10, examples/monaco-graphql-webpack/package.json:8, examples/monaco-graphql-webpack/package.json:9 | NODE_ENV | examples/graphiql-webpack/webpack.config.js:6, examples/graphiql-webpack/webpack.config.js:31, examples/monaco-graphql-webpack/webpack.config.js:7, examples/monaco-graphql-webpack/webpack.config.js:13 | development |  |  |
|  | WEBPACK_SERVE | examples/graphiql-webpack/webpack.config.js:7 |  | set by webpack-cli serve |  |
|  | ANALYZE | examples/monaco-graphql-webpack/webpack.config.js:74 |  |  |  |
|  | ESM | babel.config.js:7 |  |  |  |
|  | CDN | babel.config.js:12 |  |  |  |
|  | USE_IMPORT | packages/graphiql-toolkit/src/create-fetcher/lib.ts:258 |  |  |  |
| packages/graphql-language-service-cli/bin/graphql.js:11 | GRAPHQL_NO_NAME_WARNING |  |  | set by the bin for graphql-js |  |
| .github/workflows/release.yml:71, .github/workflows/release.yml:78, .github/workflows/release.yml:128 | PUBLISHED_PACKAGES | scripts/release-vscode.mts:20 |  |  |  |
| .github/workflows/release.yml:126 | VSCE_PAT | scripts/release-vscode.mts:103 |  |  | yes |
| .github/workflows/release.yml:127 | OVSX_PAT | scripts/release-vscode.mts:113 |  |  | yes |
| .github/workflows/release.yml:77 | GH_TOKEN |  |  | read by the gh command started at scripts/release-vscode.mts:92 | yes |
| netlify.toml:8 | PNPM_FLAGS |  |  | read by Netlify's build image |  |
| packages/vscode-graphql/package.json | graphql-config.load.*, graphql-config.dotEnvPath, vscode-graphql.* | packages/graphql-language-service-server/src/MessageProcessor.ts:214 |  | VS Code settings of the extension, passed to the server; dotEnvPath loads a .env of the user's project with dotenv |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | before | shell | targets | from_docs | note | whole_system | runner | scope | surface | port | port_in | env | interactive | configured_in | ports | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | graphiql-monorepo |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/pr.yml:21 | pnpm install --frozen-lockfile | Installs all workspace packages from pnpm-lock.yaml. | .github/workflows/pr.yml:36, .github/workflows/pr.yml:49, .github/workflows/pr.yml:64, .github/workflows/pr.yml:78, .github/workflows/pr.yml:100, .github/workflows/pr.yml:121, .github/workflows/pr.yml:140, .github/workflows/pr.yml:154, .github/workflows/pr.yml:174, .github/workflows/pr.yml:215, .github/workflows/pr.yml:233, .github/workflows/release.yml:50, .github/workflows/release.yml:112, .github/workflows/pr-graphql-compat-check.yml:48 | `{"tools": [{"name": "node 24.22.1", "at": ".node-version:1"}, {"name": "pnpm 10.34.5", "at": "package.json:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @graphiql/react |  |  | . | pnpm, --filter, @graphiql/react, exec, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/pr.yml:83 | playwright install --with-deps chromium | Installs Playwright's Chromium browser and OS dependencies for @graphiql/react's Storybook Vitest project. | .github/workflows/pr.yml:127 |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:78"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-e2e |  |  | . | pnpm, --filter, graphiql-e2e, exec, cypress, install | ci | dichiarato | .github/workflows/pr.yml:185 | exec cypress install | Installs the Cypress binary used by the end-to-end test suite. | .github/workflows/pr-graphql-compat-check.yml:65 |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:174"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-monorepo |  |  | . | pnpm, repo:resolve, graphql@16.14.2 | ci | dichiarato | .github/workflows/pr.yml:122 | pnpm repo:resolve graphql@16.14.2 | Pins the workspace graphql resolution to 16.14.2 before the GraphQL 16 compatibility build and test run. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:121"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-monorepo |  |  | . | pnpm, repo:resolve, graphql@${{ matrix.release }} | ci | dichiarato | .github/workflows/pr-graphql-compat-check.yml:51 | pnpm repo:resolve graphql@${{ matrix.release }} | Pins the workspace graphql resolution to each matrix target (^16, 16.11.0, ^17) in the regression workflow. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:48"}]` | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-monorepo |  |  | . | pnpm, install, --no-frozen-lockfile | ci | dichiarato | .github/workflows/pr.yml:123 | pnpm install --no-frozen-lockfile | Re-resolves dependencies after pinning an alternate graphql version. | .github/workflows/pr-graphql-compat-check.yml:53 |  | not measured | `[{"root": ".", "argv": ["pnpm", "repo:resolve", "graphql@16.14.2"], "declared_in": ".github/workflows/pr.yml:122"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-monorepo |  |  | . | node, scripts/set-resolution.mts | project | dichiarato | package.json:48 | "repo:resolve": "node scripts/set-resolution.mts" | Rewrites a package resolution across the monorepo manifests for compatibility testing. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | graphiql-monorepo |  |  | . | node, .github/scripts/update-cdn-versions.mjs, >, examples/graphiql-cdn/index.html | ci | dichiarato | .github/workflows/update-cdn-example.yml:29 | node .github/scripts/update-cdn-versions.mjs > examples/graphiql-cdn/index.html | Regenerates examples/graphiql-cdn/index.html with the latest published package versions and esm.sh integrity hashes. |  | `{"services": [{"name": "npm registry", "at": ".github/scripts/update-cdn-versions.mjs:40"}, {"name": "esm.sh", "at": ".github/scripts/update-cdn-versions.mjs:58"}]}` | not measured |  | yes | example-graphiql-cdn |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | example-cm6-graphql-legacy-parcel |  |  | examples/cm6-graphql-legacy-parcel | pnpm, --ignore-workspace, install | project | dichiarato | examples/cm6-graphql-legacy-parcel/README.md:16 | pnpm --ignore-workspace install | Installs the standalone CodeMirror legacy Parcel example outside the root pnpm workspace. |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | example-cm6-graphql-parcel |  |  | examples/cm6-graphql-parcel | pnpm, --ignore-workspace, install | project | dichiarato | examples/cm6-graphql-parcel/README.md:12 | pnpm --ignore-workspace install | Installs the standalone CodeMirror 6 Parcel example outside the root pnpm workspace. |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | example-graphiql-nextjs |  |  | examples/graphiql-nextjs | npm, install | project | dichiarato | examples/graphiql-nextjs/README.md:8 | npm install | Installs the standalone GraphiQL Next.js example outside the root pnpm workspace. |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | pnpm, build, --output-logs=new-only | ci | dichiarato | .github/workflows/pr.yml:24 | pnpm build --output-logs=new-only | Builds the default package and example set through Turbo in the PR workflow. | .github/workflows/pr.yml:105, .github/workflows/pr.yml:126, .github/workflows/pr.yml:220 |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:21"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | pnpm, build | ci | dichiarato | .github/workflows/pr-graphql-compat-check.yml:59 | run: pnpm build | Builds the default package set against the matrix graphql version. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:48"}, {"root": ".", "argv": ["pnpm", "repo:resolve", "graphql@${{ matrix.release }}"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:51"}, {"root": ".", "argv": ["pnpm", "install", "--no-frozen-lockfile"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:53"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | pnpm, build:graphiql, --output-logs=new-only | ci | dichiarato | .github/workflows/pr.yml:179 | pnpm build:graphiql --output-logs=new-only | Builds GraphiQL, its workspace dependencies, and the graphiql-e2e app before Cypress runs. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:174"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | node, scripts/release-vscode.mts, build | ci | dichiarato | .github/workflows/release.yml:72 | node scripts/release-vscode.mts build | Packages .vsix archives for any VS Code extensions included in PUBLISHED_PACKAGES. |  | `{"env": [{"name": "PUBLISHED_PACKAGES", "at": ".github/workflows/release.yml:71"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | pnpm, build, &&, pnpm, build-bundles, &&, pnpm, build-docs, &&, pnpm, build-demo | project | dichiarato | netlify.toml:7 | pnpm build && pnpm build-bundles && pnpm build-docs && pnpm build-demo | Builds the packages, VS Code extension bundles, TypeDoc API docs, and staged demo site for Netlify deployment. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, run, build, --filter=!example-monaco-graphql-*, --filter=!example-graphiql-webpack | project | dichiarato | package.json:16 | "build": "turbo run build | Builds every workspace package except the Monaco examples and the GraphiQL webpack example in Turbo dependency order. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, run, build, --filter=graphiql-e2e... | project | dichiarato | package.json:15 | "build:graphiql": "turbo run build --filter=graphiql-e2e..." | Builds graphiql-e2e and all of its workspace dependencies. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, run, build-bundles, --filter=vscode-graphql, --filter=vscode-graphql-execution | project | dichiarato | package.json:17 | "build-bundles": "turbo run build-bundles | Builds the esbuild extension bundles for vscode-graphql and vscode-graphql-execution. |  |  | not measured |  |  |  |  | prebuild-bundles (package.json:38) cleans existing bundles first |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo | Component Storybooks |  | . | turbo, run, build-storybook, --filter=@graphiql/react | project | dichiarato | package.json:14 | "build-storybook": "turbo run build-storybook --filter=@graphiql/react" | Builds the static Storybook site for @graphiql/react (including history and query builder stories). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | rimraf, packages/graphiql/typedoc, &&, typedoc | project | dichiarato | package.json:20 | "build-docs": "rimraf packages/graphiql/typedoc && typedoc" | Generates TypeDoc API documentation into packages/graphiql/typedoc. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | pnpm, build:clean, &&, pnpm, build | project | dichiarato | package.json:22 | "build:rebuild": "pnpm build:clean && pnpm build" | Cleans generated artifacts and runs a full default build. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, watch, build, --filter=!example-monaco-graphql-*, --filter=!example-graphiql-webpack | project | dichiarato | package.json:23 | "build:watch": "turbo watch build | Watches and rebuilds the default package set on file changes; does not exit. |  |  | not measured |  |  |  |  | aliased by watch at package.json:25 |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, run, build-demo, --filter=example-graphiql-webpack, --filter=example-monaco-graphql-webpack, --filter=graphiql-e2e | project | dichiarato | package.json:24 | "build-demo": "turbo run build-demo | Builds and stages the GraphiQL demo app and webpack demos into packages/graphiql. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, watch, build-bundles, --filter=vscode-graphql..., --output-logs=full, --log-order=stream, --no-color | project | dichiarato | package.json:26 | "watch-vscode": "turbo watch build-bundles --filter=vscode-graphql... | Watches and rebuilds vscode-graphql and its workspace dependencies; also used as the VS Code preLaunchTask watch-vscode (.vscode/tasks.json:7). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-monorepo |  |  | . | turbo, watch, build-bundles, --filter=vscode-graphql-execution..., --output-logs=full, --log-order=stream, --no-color | project | dichiarato | package.json:27 | "watch-vscode-exec": "turbo watch build-bundles --filter=vscode-graphql-execution... | Watches and rebuilds vscode-graphql-execution and its workspace dependencies; also used as the VS Code preLaunchTask watch-vscode-exec (.vscode/tasks.json:28). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | cm6-graphql |  |  | packages/cm6-graphql | pnpm, types:check, &&, node, build.mjs | project | dichiarato | packages/cm6-graphql/package.json:12 | "build": "pnpm types:check && node build.mjs" | Type-checks cm6-graphql and builds its Lezer grammar and bundles with @marijn/buildtool. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | codemirror-graphql |  |  | packages/codemirror-graphql | tsc, -p, tsconfig.json, &&, tsc, -p, tsconfig.esm.json, &&, node, ../../scripts/renameFileExtensions.mts, ./esm/{**,!**/__tests__/}/*.js, ., .esm.js | project | dichiarato | packages/codemirror-graphql/package.json:38 | "build": "tsc -p tsconfig.json && tsc -p tsconfig.esm.json | Compiles codemirror-graphql to CommonJS and ESM and renames ESM outputs to .esm.js. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-e2e |  |  | packages/graphiql-e2e | pnpm, types:check, &&, vite, build, --mode, built, &&, node, scripts/prepare-dist.mjs | project | dichiarato | packages/graphiql-e2e/package.json:9 | "build": "pnpm types:check && vite build --mode built && node scripts/prepare-dist.mjs" | Type-checks and builds the demo page with Vite into dist/ and arranges assets under dist/e2e/assets. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql-e2e |  |  | packages/graphiql-e2e | node, scripts/build-demo.mjs | project | dichiarato | packages/graphiql-e2e/package.json:10 | "build-demo": "node scripts/build-demo.mjs" | Copies dist/index.html and dist/e2e into packages/graphiql for the deployed demo site. |  | `{"commands": [{"name": "build of graphiql-e2e (turbo dependsOn build)", "at": "turbo.json:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-code-exporter |  |  | packages/graphiql-plugin-code-exporter | pnpm, types:check, &&, vite, build, &&, pnpm, postbuild | project | dichiarato | packages/graphiql-plugin-code-exporter/package.json:34 | "build": "pnpm types:check && vite build && pnpm postbuild" | Type-checks, builds the library with Vite, and copies graphiql-code-exporter.d.ts into dist/. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-code-exporter |  |  | packages/graphiql-plugin-code-exporter | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-plugin-code-exporter/package.json:33 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/plugin-code-exporter in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-collections |  |  | packages/graphiql-plugin-collections | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql-plugin-collections/package.json:37 | "build": "pnpm types:check && vite build" | Type-checks and builds @graphiql/plugin-collections with Vite. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-collections |  |  | packages/graphiql-plugin-collections | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-plugin-collections/package.json:36 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/plugin-collections in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-doc-explorer |  |  | packages/graphiql-plugin-doc-explorer | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql-plugin-doc-explorer/package.json:37 | "build": "pnpm types:check && vite build" | Type-checks and builds @graphiql/plugin-doc-explorer with Vite. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-doc-explorer |  |  | packages/graphiql-plugin-doc-explorer | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-plugin-doc-explorer/package.json:36 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/plugin-doc-explorer in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-doc-explorer | Component Storybooks |  | packages/graphiql-plugin-doc-explorer | storybook, build | project | dichiarato | packages/graphiql-plugin-doc-explorer/package.json:38 | "build-storybook": "storybook build" | Builds the static Storybook for @graphiql/plugin-doc-explorer. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-history |  |  | packages/graphiql-plugin-history | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql-plugin-history/package.json:36 | "build": "pnpm types:check && vite build" | Type-checks and builds @graphiql/plugin-history with Vite. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-history |  |  | packages/graphiql-plugin-history | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-plugin-history/package.json:35 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/plugin-history in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-query-builder |  |  | packages/graphiql-plugin-query-builder | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql-plugin-query-builder/package.json:38 | "build": "pnpm types:check && vite build" | Type-checks and builds @graphiql/plugin-query-builder with Vite. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-query-builder |  |  | packages/graphiql-plugin-query-builder | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-plugin-query-builder/package.json:37 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/plugin-query-builder in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/plugin-query-builder | Component Storybooks |  | packages/graphiql-plugin-query-builder | storybook, build | project | dichiarato | packages/graphiql-plugin-query-builder/package.json:41 | "build-storybook": "storybook build" | Builds the static Storybook for @graphiql/plugin-query-builder. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/react |  |  | packages/graphiql-react | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql-react/package.json:44 | "build": "pnpm types:check && vite build" | Type-checks and builds @graphiql/react with Vite and declaration output. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/react |  |  | packages/graphiql-react | vite, build, --watch, --emptyOutDir=false | project | dichiarato | packages/graphiql-react/package.json:43 | "dev": "vite build --watch --emptyOutDir=false" | Rebuilds @graphiql/react in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/react | Component Storybooks |  | packages/graphiql-react | storybook, build | project | dichiarato | packages/graphiql-react/package.json:45 | "build-storybook": "storybook build" | Builds the static Storybook site for @graphiql/react, @graphiql/plugin-history, and @graphiql/plugin-query-builder. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/toolkit |  |  | packages/graphiql-toolkit | pnpm, types:check, &&, tsup | project | dichiarato | packages/graphiql-toolkit/package.json:23 | "build": "pnpm types:check && tsup" | Type-checks and builds @graphiql/toolkit with tsup. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @graphiql/toolkit |  |  | packages/graphiql-toolkit | tsup, --watch | project | dichiarato | packages/graphiql-toolkit/package.json:24 | "dev": "tsup --watch" | Rebuilds @graphiql/toolkit in watch mode; does not exit. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphiql |  |  | packages/graphiql | pnpm, types:check, &&, vite, build | project | dichiarato | packages/graphiql/package.json:42 | "build": "pnpm types:check && vite build" | Type-checks and builds the graphiql package with Vite. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphql-language-service-cli |  |  | packages/graphql-language-service-cli | tsc, -p, tsconfig.json, &&, tsc, -p, tsconfig.esm.json | project | dichiarato | packages/graphql-language-service-cli/package.json:28 | "build": "tsc -p tsconfig.json && tsc -p tsconfig.esm.json" | Compiles graphql-language-service-cli to CommonJS and ESM. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphql-language-service-server |  |  | packages/graphql-language-service-server | tsc, -p, tsconfig.json, &&, tsc, -p, tsconfig.esm.json | project | dichiarato | packages/graphql-language-service-server/package.json:34 | "build": "tsc -p tsconfig.json && tsc -p tsconfig.esm.json" | Compiles graphql-language-service-server to CommonJS and ESM. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | graphql-language-service |  |  | packages/graphql-language-service | tsc, -p, tsconfig.json, &&, tsc, -p, tsconfig.esm.json | project | dichiarato | packages/graphql-language-service/package.json:52 | "build": "tsc -p tsconfig.json && tsc -p tsconfig.esm.json" | Compiles graphql-language-service to CommonJS and ESM. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | monaco-graphql |  |  | packages/monaco-graphql | tsc, -p, tsconfig.json, &&, tsc, -p, tsconfig.esm.json | project | dichiarato | packages/monaco-graphql/package.json:72 | "build": "tsc -p tsconfig.json && tsc -p tsconfig.esm.json" | Compiles monaco-graphql and its web worker to CommonJS and ESM. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql |  |  | packages/vscode-graphql | tsc, -p, tsconfig.json | project | dichiarato | packages/vscode-graphql/package.json:174 | "build": "tsc -p tsconfig.json" | Compiles vscode-graphql TypeScript sources into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql |  |  | packages/vscode-graphql | node, esbuild | project | dichiarato | packages/vscode-graphql/package.json:177 | "compile": "node esbuild" | Bundles the VS Code extension and its IPC/stdio language server entrypoints into out/. |  |  | not measured |  |  |  |  | also invoked via build-bundles at packages/vscode-graphql/package.json:178 |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql |  |  | packages/vscode-graphql | vsce, package, --no-dependencies | project | dichiarato | packages/vscode-graphql/package.json:179 | "vsce:package": "vsce package --no-dependencies" | Packages the vscode-graphql .vsix archive. |  | `{"commands": [{"name": "pnpm compile (bundles out/)", "at": "packages/vscode-graphql/package.json:177"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql-execution |  |  | packages/vscode-graphql-execution | tsc, -p, tsconfig.json | project | dichiarato | packages/vscode-graphql-execution/package.json:85 | "build": "tsc -p tsconfig.json" | Compiles vscode-graphql-execution TypeScript sources. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql-execution |  |  | packages/vscode-graphql-execution | node, esbuild.js | project | dichiarato | packages/vscode-graphql-execution/package.json:87 | "compile": "node esbuild.js" | Bundles vscode-graphql-execution into out/extension.js. |  |  | not measured |  |  |  |  | also invoked via build-bundles at packages/vscode-graphql-execution/package.json:88 |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql-execution |  |  | packages/vscode-graphql-execution | pnpm, compile, &&, vsce, package, --no-dependencies | project | dichiarato | packages/vscode-graphql-execution/package.json:89 | "vsce:package": "pnpm compile && vsce package --no-dependencies" | Bundles and packages the vscode-graphql-execution .vsix archive. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | vscode-graphql-syntax |  |  | packages/vscode-graphql-syntax | vsce, package, --no-dependencies | project | dichiarato | packages/vscode-graphql-syntax/package.json:165 | "vsce:package": "vsce package --no-dependencies" | Packages the vscode-graphql-syntax TextMate grammar .vsix archive. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-cm6-graphql-legacy-parcel |  |  | examples/cm6-graphql-legacy-parcel | parcel, build, src/index.html, --public-url, / | project | dichiarato | examples/cm6-graphql-legacy-parcel/package.json:9 | "build": "parcel build src/index.html --public-url /" | Builds the legacy CodeMirror Parcel example into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-cm6-graphql-parcel |  |  | examples/cm6-graphql-parcel | parcel, build, src/index.html, --public-url, / | project | dichiarato | examples/cm6-graphql-parcel/package.json:9 | "build": "parcel build src/index.html --public-url /" | Builds the CodeMirror 6 Parcel example into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-cm6-graphql-parcel |  |  | examples/cm6-graphql-parcel | pnpm, build, &&, node, -e, require('node:fs').cpSync('dist', '../../packages/graphiql/cm6/dist', { recursive: true }) | project | dichiarato | examples/cm6-graphql-parcel/package.json:10 | "build-demo": "pnpm build && node -e | Builds the CodeMirror 6 Parcel example and copies dist/ into packages/graphiql/cm6/dist. |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-cdn |  |  | examples/graphiql-cdn | copy, index.html, ../../packages/graphiql/cdn/ | project | dichiarato | examples/graphiql-cdn/package.json:8 | "build-demo": "copy index.html ../../packages/graphiql/cdn/" | Copies the CDN example HTML page into packages/graphiql/cdn/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-nextjs |  |  | examples/graphiql-nextjs | next, build, --webpack | project | dichiarato | examples/graphiql-nextjs/package.json:8 | "build": "next build --webpack" | Builds the standalone GraphiQL Next.js example with Webpack. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-vite-react-router |  |  | examples/graphiql-vite-react-router | react-router, build | project | dichiarato | examples/graphiql-vite-react-router/package.json:9 | "build": "react-router build" | Builds the GraphiQL React Router example into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-vite |  |  | examples/graphiql-vite | vite, build | project | dichiarato | examples/graphiql-vite/package.json:18 | "build": "vite build" | Builds the GraphiQL Vite example into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-webpack |  |  | examples/graphiql-webpack | webpack-cli | project | dichiarato | examples/graphiql-webpack/package.json:8 | "build": "webpack-cli" | Builds the GraphiQL webpack example bundle into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-graphiql-webpack |  |  | examples/graphiql-webpack | node, ../../scripts/stage-demo.mts, webpack | project | dichiarato | examples/graphiql-webpack/package.json:9 | "build-demo": "node ../../scripts/stage-demo.mts webpack" | Stages the built webpack example into packages/graphiql/webpack. |  | `{"commands": [{"name": "build of example-graphiql-webpack (turbo dependsOn build)", "at": "turbo.json:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-monaco-graphql-nextjs |  |  | examples/monaco-graphql-nextjs | next, build, --webpack | project | dichiarato | examples/monaco-graphql-nextjs/package.json:12 | "build": "next build --webpack" | Builds the Monaco GraphQL Next.js example with Webpack. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-monaco-graphql-react-vite |  |  | examples/monaco-graphql-react-vite | vite, build | project | dichiarato | examples/monaco-graphql-react-vite/package.json:21 | "build": "vite build" | Builds the Monaco GraphQL Vite example into dist/. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-monaco-graphql-webpack |  |  | examples/monaco-graphql-webpack | cross-env, NODE_ENV=production, webpack-cli | project | dichiarato | examples/monaco-graphql-webpack/package.json:8 | "build": "cross-env NODE_ENV=production webpack-cli" | Builds the Monaco GraphQL webpack example in production mode. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | example-monaco-graphql-webpack |  |  | examples/monaco-graphql-webpack | node, ../../scripts/stage-demo.mts, monaco | project | dichiarato | examples/monaco-graphql-webpack/package.json:10 | "build-demo": "node ../../scripts/stage-demo.mts monaco" | Stages the built Monaco webpack example into packages/graphiql/monaco. |  | `{"commands": [{"name": "build of example-monaco-graphql-webpack (turbo dependsOn build)", "at": "turbo.json:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | pnpm, test, --output-logs=new-only | ci | dichiarato | .github/workflows/pr.yml:84 | pnpm test --output-logs=new-only | Runs the repository script tests (node:test) and all package Vitest suites (including @graphiql/react's Playwright Storybook browser tests). | .github/workflows/pr.yml:128 |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:78"}, {"root": ".", "argv": ["pnpm", "--filter", "@graphiql/react", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/pr.yml:83"}]` |  |  |  |  | yes | vitest | unit |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | pnpm, test | ci | dichiarato | .github/workflows/pr-graphql-compat-check.yml:62 | run: pnpm test | Runs the script tests and all package Vitest suites against each matrix graphql version. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:48"}, {"root": ".", "argv": ["pnpm", "repo:resolve", "graphql@${{ matrix.release }}"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:51"}, {"root": ".", "argv": ["pnpm", "install", "--no-frozen-lockfile"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:53"}, {"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:59"}]` |  |  |  |  | yes | vitest | unit |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | pnpm, test:scripts, &&, turbo, run, test, --filter=./packages/* | project | dichiarato | package.json:50 | "test": "pnpm test:scripts && turbo run test --filter='./packages/*'" | Runs scripts/*.spec.mts with node:test and runs every package's Vitest suite via Turbo. |  |  | not measured |  | yes |  |  | aliased by t at package.json:49 | yes | vitest | unit |  |  |  |  |  |  |  |  |
| tests | graphiql-monorepo |  | package.json:50 | . | node, --test, scripts/*.spec.mts | project | dichiarato | package.json:51 | "test:scripts": "node --test scripts/*.spec.mts" | Runs the repository maintenance and workflow tests under scripts/. |  |  | not measured |  | yes |  |  |  |  | node:test | unit |  |  |  |  |  |  |  |  |
| tests | graphiql-monorepo |  |  | . | pnpm, test:consumers | ci | dichiarato | .github/workflows/pr.yml:109 | pnpm test:consumers | Packs workspace libraries and verifies they install and resolve cleanly in consumer fixtures across Node 22 and 24. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:100"}, {"root": ".", "argv": ["pnpm", "build", "--output-logs=new-only"], "declared_in": ".github/workflows/pr.yml:105"}]` |  |  |  |  |  | node | integration |  |  |  |  |  |  |  |  |
| tests | graphiql-monorepo |  |  | . | node, scripts/check-package-consumers.mts | project | dichiarato | package.json:52 | "test:consumers": "node scripts/check-package-consumers.mts" | Verifies packed workspace tarballs against ESM, CJS, and TypeScript consumer fixtures. |  | `{"commands": [{"name": "pnpm build", "at": ".github/workflows/pr.yml:105"}]}` | not measured |  |  |  |  |  |  | node | integration |  |  |  |  |  |  |  |  |
| tests | graphiql-e2e | Demo page |  | . | pnpm, --filter, graphiql-e2e, e2e:built | ci | dichiarato | .github/workflows/pr.yml:190 | pnpm --filter graphiql-e2e e2e:built | Runs the Cypress E2E suite in Chrome against the built demo served by test/e2e-server on port 8080. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/pr.yml:174"}, {"root": ".", "argv": ["pnpm", "build:graphiql", "--output-logs=new-only"], "declared_in": ".github/workflows/pr.yml:179"}, {"root": ".", "argv": ["pnpm", "--filter", "graphiql-e2e", "exec", "cypress", "install"], "declared_in": ".github/workflows/pr.yml:185"}]` |  |  |  |  |  | cypress | ui | web | 8080 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-monorepo | Demo page |  | . | pnpm, e2e | ci | dichiarato | .github/workflows/pr-graphql-compat-check.yml:71 | run: pnpm e2e | Runs Cypress E2E against GraphQL 16, excluding the incremental-delivery spec. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:59"}, {"root": ".", "argv": ["pnpm", "--filter", "graphiql-e2e", "exec", "cypress", "install"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:65"}]` |  |  |  |  |  | cypress | ui | web | 8080 | packages/graphiql-e2e/cypress.config.ts:13 | `{"CYPRESS_excludeSpecPattern": "cypress/e2e/incremental-delivery.cy.ts"}` |  |  |  |  |
| tests | graphiql-monorepo | Demo page |  | . | pnpm, e2e | ci | dichiarato | .github/workflows/pr-graphql-compat-check.yml:75 | run: pnpm e2e | Runs the full Cypress E2E suite against GraphQL 17. |  |  | not measured | `[{"root": ".", "argv": ["pnpm", "build"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:59"}, {"root": ".", "argv": ["pnpm", "--filter", "graphiql-e2e", "exec", "cypress", "install"], "declared_in": ".github/workflows/pr-graphql-compat-check.yml:65"}]` |  |  |  |  |  | cypress | ui | web | 8080 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-monorepo | Demo page |  | . | pnpm, build:graphiql, &&, pnpm, --filter, graphiql-e2e, e2e:built | project | dichiarato | package.json:30 | "e2e:built": "pnpm build:graphiql && pnpm --filter graphiql-e2e e2e:built" | Builds GraphiQL and runs the Cypress E2E suite against the built demo on port 8080. |  |  | not measured |  | yes |  |  | aliased by e2e at package.json:29 |  | cypress | ui | web | 8080 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-monorepo | Demo page |  | . | pnpm, build:graphiql, &&, pnpm, --filter, graphiql-e2e, e2e:source | project | dichiarato | package.json:31 | "e2e:source": "pnpm build:graphiql && pnpm --filter graphiql-e2e e2e:source" | Builds GraphiQL and runs the Cypress E2E suite against the Vite dev server on port 5173. |  |  | not measured |  | yes |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-monorepo | Demo page |  | . | pnpm, build:graphiql, &&, pnpm, --filter, graphiql-e2e, cypress-open | project | dichiarato | package.json:28 | "cypress-open": "pnpm build:graphiql && pnpm --filter graphiql-e2e cypress-open" | Builds GraphiQL, starts the source dev servers, and opens the interactive Cypress runner. |  |  | not measured |  | yes |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  | yes |  |  |  |
| tests | graphiql-e2e | Demo page |  | packages/graphiql-e2e | start-server-and-test, server:built, http://localhost:8080, cypress:run:built | project | dichiarato | packages/graphiql-e2e/package.json:22 | "e2e:built": "start-server-and-test server:built http://localhost:8080 cypress:run:built" | Starts the Express test server on the built demo and runs Cypress headlessly in Chrome. |  | `{"commands": [{"name": "pnpm build:graphiql", "at": "package.json:30"}]}` | not measured |  |  |  |  |  |  | cypress | ui | web | 8080 | packages/graphiql-e2e/package.json:22 |  |  |  |  |  |
| tests | graphiql-e2e | Demo page |  | packages/graphiql-e2e | start-server-and-test, start:source, http-get://localhost:8080/graphql?query={test { id }}\|http://localhost:5173, cypress:run:source | project | dichiarato | packages/graphiql-e2e/package.json:21 | "e2e:source": "start-server-and-test start:source | Starts the Express test server and Vite dev server and runs Cypress against source on port 5173. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/package.json:21 |  |  |  |  |  |
| tests | graphiql-e2e | Demo page |  | packages/graphiql-e2e | start-server-and-test, start:source, http-get://localhost:8080/graphql?query={test { id }}\|http://localhost:5173, cypress:open:source | project | dichiarato | packages/graphiql-e2e/package.json:20 | "cypress-open": "start-server-and-test start:source | Starts the source dev servers and opens the interactive Cypress UI. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/package.json:20 |  | yes |  |  |  |
| tests | graphiql-e2e | Demo page |  | packages/graphiql-e2e | start-server-and-test, start:source, http-get://localhost:8080/graphql?query={test { id }}\|http://localhost:5173, cypress:a11y:update | project | dichiarato | packages/graphiql-e2e/package.json:23 | "test:a11y:update": "start-server-and-test start:source | Starts the source dev servers and rewrites the Cypress accessibility baseline snapshot. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/package.json:23 |  |  |  |  |  |
| tests | graphiql-e2e | Demo page | packages/graphiql-e2e/package.json:22 | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=built, cypress, run, --browser, chrome | project | dichiarato | packages/graphiql-e2e/package.json:17 | "cypress:run:built": "cross-env GRAPHIQL_E2E_TARGET=built cypress run --browser chrome" | Runs the Cypress specs in Chrome against an already-running built server on port 8080. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 8080 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-e2e | Demo page | packages/graphiql-e2e/package.json:21 | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=source, cypress, run, --browser, chrome | project | dichiarato | packages/graphiql-e2e/package.json:16 | "cypress:run:source": "cross-env GRAPHIQL_E2E_TARGET=source cypress run --browser chrome" | Runs the Cypress specs in Chrome against an already-running Vite dev server on port 5173. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | graphiql-e2e | Demo page | packages/graphiql-e2e/package.json:20 | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=source, cypress, open, --browser, chrome | project | dichiarato | packages/graphiql-e2e/package.json:18 | "cypress:open:source": "cross-env GRAPHIQL_E2E_TARGET=source cypress open --browser chrome" | Opens the interactive Cypress UI against the Vite dev server on port 5173. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  | yes |  |  |  |
| tests | graphiql-e2e | Demo page | packages/graphiql-e2e/package.json:23 | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=source, CYPRESS_A11Y_UPDATE_BASELINE=1, cypress, run, --browser, chrome, --spec, cypress/e2e/a11y.cy.ts | project | dichiarato | packages/graphiql-e2e/package.json:19 | "cypress:a11y:update": "cross-env GRAPHIQL_E2E_TARGET=source CYPRESS_A11Y_UPDATE_BASELINE=1 | Runs the accessibility spec to update cypress/.a11y-baseline.json. |  |  | not measured |  |  |  |  |  |  | cypress | ui | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| tests | cm6-graphql |  |  | packages/cm6-graphql | vitest, run | project | dichiarato | packages/cm6-graphql/package.json:14 | "test": "vitest run" | Runs the cm6-graphql Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |
| tests | codemirror-graphql |  |  | packages/codemirror-graphql | vitest, run | project | dichiarato | packages/codemirror-graphql/package.json:39 | "test": "vitest run" | Runs the codemirror-graphql Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/codemirror-graphql/vitest.config.mts:1 |  |  |
| tests | @graphiql/plugin-collections |  |  | packages/graphiql-plugin-collections | vitest, run | project | dichiarato | packages/graphiql-plugin-collections/package.json:38 | "test": "vitest run" | Runs the @graphiql/plugin-collections Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql-plugin-collections/vitest.config.mts:6 |  |  |
| tests | @graphiql/plugin-doc-explorer |  |  | packages/graphiql-plugin-doc-explorer | vitest, run | project | dichiarato | packages/graphiql-plugin-doc-explorer/package.json:40 | "test": "vitest run" | Runs the @graphiql/plugin-doc-explorer Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql-plugin-doc-explorer/vitest.config.mts:5 |  |  |
| tests | @graphiql/plugin-history |  |  | packages/graphiql-plugin-history | vitest, run | project | dichiarato | packages/graphiql-plugin-history/package.json:37 | "test": "vitest run" | Runs the @graphiql/plugin-history Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql-plugin-history/vitest.config.mts:5 |  |  |
| tests | @graphiql/plugin-query-builder |  |  | packages/graphiql-plugin-query-builder | vitest, run | project | dichiarato | packages/graphiql-plugin-query-builder/package.json:39 | "test": "vitest run" | Runs the @graphiql/plugin-query-builder Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql-plugin-query-builder/vitest.config.mts:5 |  |  |
| tests | @graphiql/react | Component Storybooks |  | packages/graphiql-react | vitest, run, --typecheck | project | dichiarato | packages/graphiql-react/package.json:47 | "test": "vitest run --typecheck" | Runs both the @graphiql/react unit/typecheck Vitest project in jsdom and the storybook browser project in headless Chromium via @vitest/browser-playwright. |  | `{"commands": [{"name": "playwright install --with-deps chromium", "at": ".github/workflows/pr.yml:83"}]}` | not measured |  |  |  |  | the storybook project also exercises stories from @graphiql/plugin-history and @graphiql/plugin-query-builder (packages/graphiql-react/.storybook/main.ts:6-7); Vitest allocates an ephemeral browser port |  | vitest | ui | web |  |  |  |  | packages/graphiql-react/vitest.config.mts:10 |  |  |
| tests | @graphiql/toolkit |  |  | packages/graphiql-toolkit | vitest, run | project | dichiarato | packages/graphiql-toolkit/package.json:25 | "test": "vitest run" | Runs the @graphiql/toolkit Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql-toolkit/vitest.config.mts:1 |  |  |
| tests | graphiql |  |  | packages/graphiql | vitest, run | project | dichiarato | packages/graphiql/package.json:43 | "test": "vitest run" | Runs the graphiql Vitest suite in jsdom. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphiql/vitest.config.mts:5 |  |  |
| tests | graphql-language-service-cli |  |  | packages/graphql-language-service-cli | vitest, run | project | dichiarato | packages/graphql-language-service-cli/package.json:30 | "test": "vitest run" | Runs the graphql-language-service-cli Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphql-language-service-cli/vitest.config.mts:1 |  |  |
| tests | graphql-language-service-server |  |  | packages/graphql-language-service-server | vitest, run | project | dichiarato | packages/graphql-language-service-server/package.json:35 | "test": "vitest run" | Runs the graphql-language-service-server Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphql-language-service-server/vitest.config.mts:1 |  |  |
| tests | graphql-language-service |  |  | packages/graphql-language-service | vitest, run | project | dichiarato | packages/graphql-language-service/package.json:55 | "test": "vitest run" | Runs the graphql-language-service Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/graphql-language-service/vitest.config.mts:1 |  |  |
| tests | monaco-graphql |  |  | packages/monaco-graphql | vitest, run | project | dichiarato | packages/monaco-graphql/package.json:74 | "test": "vitest run" | Runs the monaco-graphql Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/monaco-graphql/vitest.config.mts:1 |  |  |
| tests | vscode-graphql-syntax |  |  | packages/vscode-graphql-syntax | vitest, run | project | dichiarato | packages/vscode-graphql-syntax/package.json:166 | "test": "vitest run" | Runs the vscode-graphql-syntax TextMate grammar Vitest suite. |  |  | not measured |  |  |  |  |  |  | vitest | unit |  |  |  |  |  | packages/vscode-graphql-syntax/vitest.config.mts:1 |  |  |
| starts |  | Demo app |  | . | turbo, watch, dev, --filter=graphiql-e2e | project | dichiarato | package.json:10 | "dev:graphiql": "turbo watch dev --filter=graphiql-e2e" | Builds workspace dependencies, watches them with Turbo, and starts the GraphiQL demo Vite dev server alongside the Express GraphQL test server. |  |  | not measured |  |  |  |  |  | yes |  |  | web |  |  |  |  |  | `[{"service": "graphiql-e2e", "port": 5173, "port_in": "packages/graphiql-e2e/cypress.config.ts:13"}, {"service": "test-server", "port": 8080, "port_in": "packages/graphiql-e2e/package.json:13"}]` |  |
| starts | graphiql-monorepo | GraphiQL Vite example |  | . | turbo, watch, dev, --filter=example-graphiql-vite | project | dichiarato | package.json:12 | "dev:example-vite": "turbo watch dev --filter=example-graphiql-vite" | Builds workspace dependencies and starts the GraphiQL Vite example dev server through Turbo. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | graphiql-monorepo | GraphiQL Next.js example |  | . | turbo, run, dev, --filter=example-graphiql-nextjs... | project | dichiarato | package.json:11 | "dev:example-nextjs": "turbo run dev --filter=example-graphiql-nextjs..." | Intended root wrapper to start the GraphiQL Next.js example through Turbo. |  |  | not measured |  |  |  |  | examples/graphiql-nextjs is outside pnpm-workspace.yaml, so Turbo has no matching workspace package for this filter |  |  |  | web | 3000 | examples/graphiql-nextjs/README.md:12 |  |  |  |  |  |
| starts | graphiql-monorepo | Component Storybooks |  | . | turbo, watch, storybook, --filter=@graphiql/react | project | dichiarato | package.json:13 | "storybook": "turbo watch storybook --filter=@graphiql/react" | Builds workspace dependencies and starts the @graphiql/react Storybook dev server on port 6006. |  |  | not measured |  |  |  |  |  |  |  |  | web | 6006 | packages/graphiql-react/package.json:46 |  |  |  |  |  |
| starts | graphiql-e2e | Demo app |  | packages/graphiql-e2e | concurrently, pnpm server:source, pnpm vite:source | project | dichiarato | packages/graphiql-e2e/package.json:12 | "start:source": "concurrently 'pnpm server:source' 'pnpm vite:source'" | Starts the Express GraphQL test server on port 8080 and the Vite demo dev server on port 5173 together. |  |  | not measured |  |  |  |  | also invoked by dev at packages/graphiql-e2e/package.json:11 |  |  |  | web |  |  |  |  |  | `[{"service": "test-server", "port": 8080, "port_in": "packages/graphiql-e2e/package.json:13"}, {"service": "graphiql-e2e", "port": 5173, "port_in": "packages/graphiql-e2e/cypress.config.ts:13"}]` |  |
| starts | graphiql-e2e | Demo page | packages/graphiql-e2e/package.json:12 | packages/graphiql-e2e | vite, --mode, source | project | dichiarato | packages/graphiql-e2e/package.json:15 | "vite:source": "vite --mode source" | Serves the GraphiQL demo page from source with Vite and proxies /graphql, /resources, and /subscriptions to localhost:8080. |  | `{"services": [{"name": "E2E test server on localhost:8080", "at": "packages/graphiql-e2e/vite.config.mts:73"}]}` | not measured |  |  |  |  |  |  |  |  | web | 5173 | packages/graphiql-e2e/cypress.config.ts:13 |  |  |  |  |  |
| starts | graphiql-e2e | Demo page |  | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=built, PORT=8080, node, test/e2e-server | project | dichiarato | packages/graphiql-e2e/package.json:14 | "server:built": "cross-env GRAPHIQL_E2E_TARGET=built PORT=8080 node test/e2e-server" | Starts the Express server on port 8080 serving both the built demo bundle from dist/ and the test GraphQL HTTP/WebSocket endpoints. |  | `{"commands": [{"name": "build of graphiql-e2e (dist/)", "at": "packages/graphiql-e2e/test/e2e-server.js:72"}]}` | not measured |  |  |  |  |  |  |  |  | web | 8080 | packages/graphiql-e2e/package.json:14 |  |  |  |  |  |
| starts | test-server |  | packages/graphiql-e2e/package.json:12 | packages/graphiql-e2e | cross-env, GRAPHIQL_E2E_TARGET=source, PORT=8080, node, test/e2e-server | project | dichiarato | packages/graphiql-e2e/package.json:13 | "server:source": "cross-env GRAPHIQL_E2E_TARGET=source PORT=8080 node test/e2e-server" | Starts the Express GraphQL HTTP/WebSocket test server on port 8080 in source mode (redirecting / to Vite on port 5173). |  |  | not measured |  |  |  |  |  |  |  |  |  | 8080 | packages/graphiql-e2e/package.json:13 |  |  |  |  |  |
| starts | @graphiql/react | Component Storybooks |  | packages/graphiql-react | storybook, dev, -p, 6006 | project | dichiarato | packages/graphiql-react/package.json:46 | "storybook": "storybook dev -p 6006" | Starts the @graphiql/react Storybook dev server (including history and query builder stories) on port 6006. |  |  | not measured |  |  |  |  |  |  |  |  | web | 6006 | packages/graphiql-react/package.json:46 |  |  |  |  |  |
| starts | @graphiql/plugin-doc-explorer | Component Storybooks |  | packages/graphiql-plugin-doc-explorer | storybook, dev, -p, 6007 | project | dichiarato | packages/graphiql-plugin-doc-explorer/package.json:39 | "storybook": "storybook dev -p 6007" | Starts the @graphiql/plugin-doc-explorer Storybook dev server on port 6007. |  |  | not measured |  |  |  |  |  |  |  |  | web | 6007 | packages/graphiql-plugin-doc-explorer/package.json:39 |  |  |  |  |  |
| starts | @graphiql/plugin-query-builder | Component Storybooks |  | packages/graphiql-plugin-query-builder | storybook, dev, -p, 6007 | project | dichiarato | packages/graphiql-plugin-query-builder/package.json:40 | "storybook": "storybook dev -p 6007" | Starts the @graphiql/plugin-query-builder Storybook dev server on port 6007. |  |  | not measured |  |  |  |  |  |  |  |  | web | 6007 | packages/graphiql-plugin-query-builder/package.json:40 |  |  |  |  |  |
| starts | graphql-language-service-cli |  |  | packages/graphql-language-service-cli | graphql-lsp | project | dichiarato | packages/graphql-language-service-cli/package.json:19 | "graphql-lsp": "./bin/graphql.js" | Runs the graphql-lsp CLI entrypoint (subcommands: server, validate, autocomplete, outline). |  | `{"commands": [{"name": "build of graphql-language-service-cli (dist/cli)", "at": "packages/graphql-language-service-cli/bin/graphql.js:14"}]}` | not measured |  |  |  |  | use graphql-lsp server -m stream for stdio LSP mode (packages/graphql-language-service-cli/README.md:83) |  |  |  |  |  |  |  |  |  |  |  |
| starts | example-cm6-graphql-legacy-parcel | CodeMirror legacy Parcel example |  | examples/cm6-graphql-legacy-parcel | parcel, src/index.html, -p, 8080 | project | dichiarato | examples/cm6-graphql-legacy-parcel/package.json:8 | "start": "parcel src/index.html -p 8080" | Starts the Parcel dev server for the legacy CodeMirror example on port 8080. |  |  | not measured |  |  |  |  |  |  |  |  | web | 8080 | examples/cm6-graphql-legacy-parcel/package.json:8 |  |  |  |  |  |
| starts | example-cm6-graphql-parcel | CodeMirror 6 Parcel example |  | examples/cm6-graphql-parcel | parcel, src/index.html, -p, 8080 | project | dichiarato | examples/cm6-graphql-parcel/package.json:8 | "start": "parcel src/index.html -p 8080" | Starts the Parcel dev server for the CodeMirror 6 example on port 8080. |  |  | not measured |  |  |  |  |  |  |  |  | web | 8080 | examples/cm6-graphql-parcel/package.json:8 |  |  |  |  |  |
| starts | example-graphiql-cdn | GraphiQL CDN example |  | . | python3, -m, http.server, 8000, --directory, examples/graphiql-cdn | project | dichiarato | examples/graphiql-cdn/README.md:12 | python3 -m http.server 8000 --directory examples/graphiql-cdn | Serves the static CDN example HTML page on port 8000. |  |  | not measured |  |  |  | yes |  |  |  |  | web | 8000 | examples/graphiql-cdn/README.md:12 |  |  |  |  |  |
| starts | example-graphiql-nextjs | GraphiQL Next.js example |  | examples/graphiql-nextjs | next, dev, --webpack | project | dichiarato | examples/graphiql-nextjs/package.json:7 | "dev": "next dev --webpack" | Starts the Next.js development server for the standalone GraphiQL example on port 3000. |  |  | not measured |  |  |  |  |  |  |  |  | web | 3000 | examples/graphiql-nextjs/README.md:12 |  |  |  |  |  |
| starts | example-graphiql-nextjs | GraphiQL Next.js example |  | examples/graphiql-nextjs | next, start | project | dichiarato | examples/graphiql-nextjs/package.json:9 | "start": "next start" | Starts the production Next.js server for the standalone GraphiQL example on port 3000. |  | `{"commands": [{"name": "next build --webpack", "at": "examples/graphiql-nextjs/package.json:8"}]}` | not measured |  |  |  |  |  |  |  |  | web | 3000 | examples/graphiql-nextjs/README.md:12 |  |  |  |  |  |
| starts | example-graphiql-vite-react-router | GraphiQL React Router example |  | examples/graphiql-vite-react-router | react-router, dev, --port, 4000 | project | dichiarato | examples/graphiql-vite-react-router/package.json:10 | "dev": "react-router dev --port 4000" | Starts the React Router Vite development server on port 4000. |  |  | not measured |  |  |  |  |  |  |  |  | web | 4000 | examples/graphiql-vite-react-router/package.json:10 |  |  |  |  |  |
| starts | example-graphiql-vite-react-router | GraphiQL React Router example |  | examples/graphiql-vite-react-router | react-router-serve, dist/server/index.js | project | dichiarato | examples/graphiql-vite-react-router/package.json:11 | "start": "react-router-serve dist/server/index.js" | Serves the built GraphiQL React Router SSR bundle. |  | `{"commands": [{"name": "react-router build", "at": "examples/graphiql-vite-react-router/package.json:9"}]}` | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-graphiql-vite | GraphiQL Vite example |  | examples/graphiql-vite | vite | project | dichiarato | examples/graphiql-vite/package.json:17 | "dev": "vite" | Starts the Vite development server for the GraphiQL Vite example. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-graphiql-vite | GraphiQL Vite example |  | examples/graphiql-vite | vite, preview | project | dichiarato | examples/graphiql-vite/package.json:19 | "start": "vite preview" | Previews the built GraphiQL Vite example. |  | `{"commands": [{"name": "vite build", "at": "examples/graphiql-vite/package.json:18"}]}` | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-graphiql-webpack | GraphiQL webpack example |  | examples/graphiql-webpack | webpack-cli, serve | project | dichiarato | examples/graphiql-webpack/package.json:10 | "start": "NODE_ENV=development webpack-cli serve" | Starts the webpack dev server with HMR for the GraphiQL webpack example on port 8080. |  |  | not measured |  |  |  |  |  |  |  |  | web | 8080 | examples/graphiql-webpack/webpack.config.js:26 | `{"NODE_ENV": "development"}` |  |  |  |  |
| starts | example-monaco-graphql-nextjs | Monaco GraphQL Next.js example |  | examples/monaco-graphql-nextjs | next, dev, --webpack | project | dichiarato | examples/monaco-graphql-nextjs/package.json:11 | "dev": "next dev --webpack" | Starts the Next.js development server for the Monaco GraphQL example. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-monaco-graphql-nextjs | Monaco GraphQL Next.js example |  | examples/monaco-graphql-nextjs | next, start | project | dichiarato | examples/monaco-graphql-nextjs/package.json:13 | "start": "next start" | Starts the production Next.js server for the Monaco GraphQL example. |  | `{"commands": [{"name": "next build --webpack", "at": "examples/monaco-graphql-nextjs/package.json:12"}]}` | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-monaco-graphql-react-vite | Monaco GraphQL Vite example |  | examples/monaco-graphql-react-vite | vite | project | dichiarato | examples/monaco-graphql-react-vite/package.json:20 | "dev": "vite" | Starts the Vite development server for the Monaco GraphQL Vite example. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-monaco-graphql-react-vite | Monaco GraphQL Vite example |  | examples/monaco-graphql-react-vite | vite, preview | project | dichiarato | examples/monaco-graphql-react-vite/package.json:22 | "start": "vite preview" | Previews the built Monaco GraphQL Vite example. |  | `{"commands": [{"name": "vite build", "at": "examples/monaco-graphql-react-vite/package.json:21"}]}` | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| starts | example-monaco-graphql-webpack | Monaco GraphQL webpack example |  | examples/monaco-graphql-webpack | cross-env, NODE_ENV=development, webpack-cli, serve | project | dichiarato | examples/monaco-graphql-webpack/package.json:9 | "start": "cross-env NODE_ENV=development webpack-cli serve" | Starts the webpack dev server for the Monaco GraphQL webpack example. |  |  | not measured |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |  |
| debug | vscode-graphql | VS Code GraphQL extension |  | . |  | project | dichiarato | .vscode/launch.json:9 | "name": "VS Code LSP Extension: Run" | Launches VS Code Extension Development Host with vscode-graphql after watch-vscode bundles it. |  |  | not measured |  |  |  |  | enabling vscode-graphql.debug also passes --nolazy --inspect=localhost:6009 to the language server child process (packages/vscode-graphql/src/extension.ts:35) |  |  |  | desktop |  |  |  |  |  |  | `{"tool": "vscode", "type": "extensionHost", "request": "launch", "runtimeExecutable": "${execPath}", "args": ["--extensionDevelopmentPath=${workspaceFolder}/packages/vscode-graphql"], "outFiles": ["${workspaceFolder}/packages/vscode-graphql/out/extension.js"], "sourceMaps": true, "preLaunchTask": "watch-vscode"}` |
| debug | vscode-graphql-execution | VS Code execution extension |  | . |  | project | dichiarato | .vscode/launch.json:33 | "name": "VS Code Exec Extension: Run" | Launches VS Code Extension Development Host with vscode-graphql-execution after watch-vscode-exec bundles it. |  |  | not measured |  |  |  |  |  |  |  |  | desktop |  |  |  |  |  |  | `{"tool": "vscode", "type": "extensionHost", "request": "launch", "runtimeExecutable": "${execPath}", "args": ["--extensionDevelopmentPath=${workspaceFolder}/packages/vscode-graphql-execution"], "outFiles": ["${workspaceFolder}/packages/vscode-graphql-execution/out/extension.js"], "sourceMaps": true, "preLaunchTask": "watch-vscode-exec"}` |
| debug | graphiql-monorepo |  |  | . |  | project | dichiarato | .vscode/launch.json:24 | "name": "test watch current file" | Runs Vitest in watch mode on the active test file under the VS Code Node debugger. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "program": "${workspaceFolder}/node_modules/vitest/vitest.mjs", "args": ["watch", "--dir", "packages", "${relativeFile}"], "cwd": "${workspaceFolder}"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | rests_on | in_daodan | before | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | test-server |  | packages/graphiql-e2e | node, --inspect, test/e2e-server | proposal | proposto | Starts the Express E2E GraphQL server with the Node.js inspector enabled. | test/e2e-server is a plain Node.js Express server; node --inspect is the documented convention to attach a debugger. | `{"GRAPHIQL_E2E_TARGET": "source", "PORT": "8080"}` | packages/graphiql-e2e/package.json:13, packages/graphiql-e2e/test/e2e-server.js:82 | not measured |  |  |  |  |
| debug | graphql-language-service-cli |  | packages/graphql-language-service-cli | node, --inspect, bin/graphql.js, server, -m, stream | proposal | proposto | Starts graphql-lsp server over stdio with the Node.js inspector enabled. | bin/graphql.js is a Node.js executable, so node --inspect is the documented convention to debug the GraphQL LSP CLI/server. |  | packages/graphql-language-service-cli/package.json:19, packages/graphql-language-service-cli/src/cli.ts:40, packages/graphql-language-service-cli/README.md:83 | not measured | `[{"root": "packages/graphql-language-service-cli", "argv": ["pnpm", "build"], "declared_in": "packages/graphql-language-service-cli/package.json:28"}]` |  |  |  |
| debug | example-graphiql-nextjs | GraphiQL Next.js example | examples/graphiql-nextjs | next, dev, --webpack | proposal | proposto | Starts the GraphiQL Next.js example dev server with the Node.js V8 inspector attached. | Next.js dev runs on Node.js and attaches the V8 inspector via NODE_OPTIONS=--inspect. | `{"NODE_OPTIONS": "--inspect"}` | examples/graphiql-nextjs/package.json:7, examples/graphiql-nextjs/README.md:12 | not measured |  | web | 3000 | examples/graphiql-nextjs/README.md:12 |
| debug | example-monaco-graphql-nextjs | Monaco GraphQL Next.js example | examples/monaco-graphql-nextjs | next, dev, --webpack | proposal | proposto | Starts the Monaco GraphQL Next.js example dev server with the Node.js V8 inspector attached. | Next.js dev runs on Node.js and attaches the V8 inspector via NODE_OPTIONS=--inspect. | `{"NODE_OPTIONS": "--inspect"}` | examples/monaco-graphql-nextjs/package.json:11 | not measured |  | web |  |  |
| debug | example-graphiql-vite-react-router | GraphiQL React Router example | examples/graphiql-vite-react-router | react-router, dev, --port, 4000 | proposal | proposto | Starts the GraphiQL React Router SSR dev server with the Node.js V8 inspector attached. | React Router Vite SSR dev server runs on Node.js and attaches the V8 inspector via NODE_OPTIONS=--inspect. | `{"NODE_OPTIONS": "--inspect"}` | examples/graphiql-vite-react-router/package.json:10 | not measured |  | web | 4000 | examples/graphiql-vite-react-router/package.json:10 |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GRAPHIQL_E2E_TARGET | Selects source (Vite on 5173) or built (Express static dist/ on 8080) mode for the E2E server and Cypress. | no | graphiql-e2e, test-server | starts, tests | packages/graphiql-e2e/test/e2e-server.js:58, packages/graphiql-e2e/cypress.config.ts:5 | yes |  | `[{"where": "script", "at": "packages/graphiql-e2e/package.json:13", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:14", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:16", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:17", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:18", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:19", "how": "literal"}]` |  |
| PORT | Listening port of test/e2e-server (defaults to 3100; scripts set 8080). | no | test-server | starts | packages/graphiql-e2e/test/e2e-server.js:82 | no | packages/graphiql-e2e/test/e2e-server.js:82 | `[{"where": "script", "at": "packages/graphiql-e2e/package.json:13", "how": "literal"}, {"where": "script", "at": "packages/graphiql-e2e/package.json:14", "how": "literal"}]` |  |
| CYPRESS_A11Y_UPDATE_BASELINE | When set to 1, tells the Cypress accessibility spec to rewrite cypress/.a11y-baseline.json. | no | graphiql-e2e | tests | packages/graphiql-e2e/cypress.config.ts:20 | no |  | `[{"where": "script", "at": "packages/graphiql-e2e/package.json:19", "how": "literal"}]` | updating accessibility baseline file |
| CYPRESS_excludeSpecPattern | Cypress override used in the GraphQL 16 regression job to skip incremental-delivery.cy.ts. | no | graphiql-e2e | tests | .github/workflows/pr-graphql-compat-check.yml:70 | no |  | `[{"where": "ci", "at": ".github/workflows/pr-graphql-compat-check.yml:70", "how": "literal"}]` | excluding Cypress specs on GraphQL 16 |
| NODE_ENV | Controls webpack mode (development vs production) and dev-only plugins in the webpack examples. | no | example-graphiql-webpack, example-monaco-graphql-webpack | builds, starts | examples/graphiql-webpack/webpack.config.js:6, examples/graphiql-webpack/webpack.config.js:31, examples/monaco-graphql-webpack/webpack.config.js:7, examples/monaco-graphql-webpack/webpack.config.js:13 | no | examples/graphiql-webpack/webpack.config.js:31 | `[{"where": "script", "at": "examples/graphiql-webpack/package.json:10", "how": "literal"}, {"where": "script", "at": "examples/monaco-graphql-webpack/package.json:8", "how": "literal"}, {"where": "script", "at": "examples/monaco-graphql-webpack/package.json:9", "how": "literal"}]` |  |
| WEBPACK_SERVE | Set by webpack-cli serve to skip GenerateSW during hot-reload development. | no | example-graphiql-webpack | starts, builds | examples/graphiql-webpack/webpack.config.js:7 | no |  |  | disabling Workbox service worker during HMR |
| ANALYZE | Enables webpack-bundle-analyzer output to build/analyzer.html in the Monaco webpack example. | no | example-monaco-graphql-webpack | builds | examples/monaco-graphql-webpack/webpack.config.js:74 | no |  |  | webpack bundle analyzer report |
| ESM | Switches babel.config.js from CommonJS to un-transpiled ES modules targeting current Node. | no | graphiql-monorepo | builds | babel.config.js:7 | no |  |  | ESM Babel output |
| CDN | Switches babel.config.js to UMD module output. | no | graphiql-monorepo | builds | babel.config.js:12 | no |  |  | UMD Babel output |
| USE_IMPORT | When set to false, loads graphql-ws with require() instead of dynamic import(). | no | @graphiql/toolkit | tests | packages/graphiql-toolkit/src/create-fetcher/lib.ts:258 | no |  |  | CJS require fallback for graphql-ws |
| PNPM_FLAGS | Passes --frozen-lockfile to Netlify's build image when installing dependencies. | no |  | prepares, builds | netlify.toml:8 | no |  | `[{"where": "deployment", "at": "netlify.toml:8", "how": "literal"}]` |  |
| CI | Guard checked by scripts/prepublish.sh so npm publish runs only inside CI. | no | graphiql-monorepo | release | scripts/prepublish.sh:12 | yes |  |  |  |
| PUBLISHED_PACKAGES | JSON list of packages published by Changesets, used by scripts/release-vscode.mts to select which .vsix extensions to build and publish. | no | graphiql-monorepo | builds, release | scripts/release-vscode.mts:20 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:71", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:78", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:128", "how": "reference"}]` | selecting VS Code extensions to package and publish |
| GH_TOKEN | GitHub token used by gh release upload to attach built .vsix files to GitHub Releases. | yes | graphiql-monorepo | release | scripts/release-vscode.mts:92 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:77", "how": "secret"}]` |  |
| VSCE_PAT | Personal access token for publishing VS Code extensions to Visual Studio Marketplace. | yes | graphiql-monorepo | release | scripts/release-vscode.mts:103 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:126", "how": "secret"}]` |  |
| OVSX_PAT | Personal access token for publishing VS Code extensions to Open VSX Registry. | yes | graphiql-monorepo | release | scripts/release-vscode.mts:113 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:127", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | external | at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Monaco GraphQL webpack example | external provider | authenticator.authenticate( | GitHub OAuth login via Netlify's OAuth client that stores a GitHub token in localStorage under ghapi before rendering the Monaco editor. | GitHub GraphQL API | examples/monaco-graphql-webpack/src/index.ts:308 | `{"from": "external", "env": []}` | GitHub token in the Monaco example |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/, working-group/ (agendas, minutes, wg.config.js and the gen-agenda script), the READMEs, CHANGELOGs, LICENSEs, RELEASING.md, DEVELOPMENT.md, CONTRIBUTING.md, SECURITY.md and .github/ISSUE_TEMPLATE have no node. | Documentation and meeting notes, not part of the running product. |
| examples/graphiql-create-react-app and examples/graphiql-parcel have no node. | Each holds only a README saying the example was removed. |
| Repository tooling files (.oxlintrc.json, .oxfmtrc.json, cspell.json, svgo.config.mjs, js-green-licenses.json, .codecov.yml, .vscode) have no node of their own. | Lint, format, spelling, licence and editor settings: tooling, not product. |
| No arrow from Netlify to the function's code: which directory Netlify deploys functions from is not written in the repository. | netlify.toml has no functions key and the folder is functions/, not Netlify's default netlify/functions; the setting presumably lives in the Netlify site's UI. |
| The Monaco example's other APIs (SpaceX) and the operations sent from monaco-graphql-webpack/src/index.ts:158 are not drawn in a flow. | Same mechanism as the GitHub introspection; kept out to keep the map at the level of parts. |
| The code exporter, the CodeMirror 5 mode, the CodeMirror 6 extension, the VS Code syntax extension and the Storybooks take part in no flow. | They are libraries or development tools whose callers are other people's applications; their only runs here are tests and stories. |
| The way the Netlify site is triggered (branch, preview deploys) is not established. | netlify.toml gives only the build command and the publish folder; the site's settings are outside the repository. |

### Of the graph

| what | class |
| --- | --- |
| the Netlify function's address /.netlify/functions/graphql comes from the folder and file name; netlify.toml names no functions directory and functions/ is not Netlify's default netlify/functions, so how Netlify finds it is not in the repository | deployment_outside_repository |
| the GraphQL API is whatever endpoint the host page or graphql-config names; the library modules have no fixed address, so their external calls go to one generic external | configured_endpoint |
| the LSP messages are joined to their caller by the vscode-languageclient constructor only; the client library sends them, no line of the project names each method | library_protocol |
| the React Router example's route comes from flatRoutes() over app/routes, and the Next.js examples' routes from app/ folders: no line writes the path / | file_based_routing |
| the other StorageAPI keys written by utility/hooks.ts (a caller-chosen storageKey) were not enumerated beyond the three pane sizes of GraphiQL.tsx | dynamic_store_key |
| stories of @graphiql/react counted from git ls-files (20 in graphiql-react plus the history and query builder stories that .storybook/main.ts adds); the exact set the Storybook test project runs depends on the globs | count_estimated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| example-monaco-graphql-webpack | Monaco GraphQL webpack example GitHub login | the page hides the editor until localStorage key ghapi is populated via GitHub OAuth through Netlify; no seeded or fixture test account exists | no_test_account |
| example-monaco-graphql-webpack | GitHub account for Monaco GraphQL webpack example | authenticating via Netlify OAuth against api.github.com/graphql requires a real GitHub account (no manual token input exists in the UI) | external_account_required |
| cm6-graphql | CodeMirror 6 GraphQL extension library | library imported by consumer apps and example-cm6-graphql-parcel | not_started |
| codemirror-graphql | CodeMirror 5 GraphQL mode library | library imported by consumer apps and example-cm6-graphql-legacy-parcel | not_started |
| @graphiql/plugin-code-exporter | Code exporter plugin library | library imported by host apps; its dev script only runs vite build --watch | not_started |
| @graphiql/plugin-collections | Collections plugin library | library imported by graphiql; its dev script only runs vite build --watch | not_started |
| @graphiql/plugin-history | History plugin library | library imported by graphiql; its dev script only runs vite build --watch and its stories run in @graphiql/react's Storybook | not_started |
| @graphiql/toolkit | GraphiQL toolkit library | library of transports and storage helpers; its dev script only runs tsup --watch | not_started |
| graphiql | GraphiQL IDE component library | React component library rendered by graphiql-e2e and the examples | not_started |
| graphql-language-service | GraphQL language service library | core parser and analysis library imported by the LSP server, Monaco, and CodeMirror packages | not_started |
| graphql-language-service-server | GraphQL LSP server library | started through graphql-language-service-cli (graphql-lsp server) or bundled inside vscode-graphql; has no standalone start script | not_started |
| monaco-graphql | Monaco GraphQL language mode and web worker library | library imported by @graphiql/react and the Monaco examples | not_started |
| vscode-graphql | VS Code GraphQL LSP extension | hosted inside VS Code; launched locally only through the VS Code extensionHost debug configuration in .vscode/launch.json | not_started |
| vscode-graphql-execution | VS Code GraphQL execution extension | hosted inside VS Code; launched locally only through the VS Code extensionHost debug configuration in .vscode/launch.json | not_started |
| vscode-graphql-syntax | VS Code GraphQL TextMate grammar extension | declarative grammar extension hosted inside VS Code with no local start or launch script | not_started |
| netlify-function | Netlify GraphQL serverless function | invoked by Netlify on /.netlify/functions/graphql; no netlify-cli or local start script is declared in the repository | not_started |
| @graphiql/plugin-code-exporter | no test script and no test files | packages/graphiql-plugin-code-exporter contains no test suite | no_tests |
| vscode-graphql | no test script and no test files | packages/vscode-graphql contains no automated test suite | no_tests |
| vscode-graphql-execution | no test script and no test files | packages/vscode-graphql-execution contains no automated test suite | no_tests |
| netlify-function | no test script and no test files | functions/ has no tests of its own | no_tests |
| test-server | no unit test script | packages/graphiql-e2e/test is exercised only indirectly by the graphiql-e2e Cypress suite | no_tests |
| example-cm6-graphql-legacy-parcel | no test script and no test files | standalone example with no automated tests | no_tests |
| example-cm6-graphql-parcel | no test script and no test files | standalone example with no automated tests | no_tests |
| example-graphiql-cdn | no test script and no test files | static CDN HTML example with no automated tests | no_tests |
| example-graphiql-nextjs | no test script and no test files | standalone Next.js example with no automated tests | no_tests |
| example-graphiql-vite-react-router | no test script and no test files | example app with no automated tests | no_tests |
| example-graphiql-vite | no test script and no test files | example app with no automated tests | no_tests |
| example-graphiql-webpack | no test script and no test files | example app with no automated tests | no_tests |
| example-monaco-graphql-nextjs | no test script and no test files | example app with no automated tests | no_tests |
| example-monaco-graphql-react-vite | no test script and no test files | example app with no automated tests | no_tests |
| example-monaco-graphql-webpack | no test script and no test files | example app with no automated tests | no_tests |
| graphiql-e2e | graphiql-e2e has only Cypress UI tests | packages/graphiql-e2e defines Cypress E2E specs and no unit test runner | no_unit_tests |
| vscode-graphql | VS Code GraphQL extension | no VS Code host or UI test drives the extension | no_ui_tests |
| vscode-graphql-execution | VS Code execution extension | no VS Code host or webview UI test drives the extension | no_ui_tests |
| @graphiql/plugin-doc-explorer | Documentation explorer Storybook | its vitest.config.mts runs jsdom unit tests only and does not enable @storybook/addon-vitest browser testing | no_ui_tests |
| example-cm6-graphql-legacy-parcel | CodeMirror legacy Parcel example | no browser test drives it | no_ui_tests |
| example-cm6-graphql-parcel | CodeMirror 6 Parcel example | no browser test drives it | no_ui_tests |
| example-graphiql-cdn | GraphiQL CDN example | no browser test drives it | no_ui_tests |
| example-graphiql-nextjs | GraphiQL Next.js example | no browser test drives it | no_ui_tests |
| example-graphiql-vite-react-router | GraphiQL React Router example | no browser test drives it | no_ui_tests |
| example-graphiql-vite | GraphiQL Vite example | no browser test drives it | no_ui_tests |
| example-graphiql-webpack | GraphiQL webpack example | no browser test drives it | no_ui_tests |
| example-monaco-graphql-nextjs | Monaco GraphQL Next.js example | no browser test drives it | no_ui_tests |
| example-monaco-graphql-react-vite | Monaco GraphQL Vite example | no browser test drives it | no_ui_tests |
| example-monaco-graphql-webpack | Monaco GraphQL webpack example | no browser test drives it | no_ui_tests |
| graphiql-e2e | Vite dev server for Demo page | browser bundle served by Vite; no debug launcher is configured for the frontend | no_debug |
| @graphiql/react | Component Storybook | browser Storybook dev server; no debug configuration | no_debug |
| @graphiql/plugin-doc-explorer | Component Storybook | browser Storybook dev server; no debug configuration | no_debug |
| @graphiql/plugin-query-builder | Component Storybook | browser Storybook dev server; no debug configuration | no_debug |
| example-cm6-graphql-legacy-parcel | CodeMirror legacy Parcel example | browser bundle served by Parcel; no debug configuration | no_debug |
| example-cm6-graphql-parcel | CodeMirror 6 Parcel example | browser bundle served by Parcel; no debug configuration | no_debug |
| example-graphiql-cdn | GraphiQL CDN example | static HTML page served by Python http.server; no debug configuration | no_debug |
| example-graphiql-vite | GraphiQL Vite example | browser bundle served by Vite; no debug configuration | no_debug |
| example-graphiql-webpack | GraphiQL webpack example | browser bundle served by webpack-dev-server; no debug configuration | no_debug |
| example-monaco-graphql-react-vite | Monaco GraphQL Vite example | browser bundle served by Vite; no debug configuration | no_debug |
| example-monaco-graphql-webpack | Monaco GraphQL webpack example | browser bundle served by webpack-dev-server; no debug configuration | no_debug |
| example-graphiql-vite | dev (vite) and start (vite preview) ports | neither package.json, vite.config.mjs, nor README.md names a port; relies on Vite defaults | port_not_declared |
| example-graphiql-vite-react-router | start (react-router-serve dist/server/index.js) port | only dev declares --port 4000; start relies on react-router-serve's default | port_not_declared |
| example-monaco-graphql-nextjs | dev (next dev --webpack) and start (next start) ports | no file in examples/monaco-graphql-nextjs names a port; relies on Next.js default | port_not_declared |
| example-monaco-graphql-react-vite | dev (vite) and start (vite preview) ports | no file in examples/monaco-graphql-react-vite names a port; relies on Vite defaults | port_not_declared |
| example-monaco-graphql-webpack | start (webpack-cli serve) port | no file in examples/monaco-graphql-webpack names a port; relies on webpack-dev-server default | port_not_declared |
| graphiql-monorepo | check:lockfile, types:check, build-bundles-clean, build-clean, build:clean, prebuild-bundles, oxlint, fix, license-check, lint, lint-cspell, lint-fix, prepublishOnly, format, format-check, svgo, svgo-check, ci:version, release, repo:lint, repo:fix, gen-agenda; CI: pnpm dedupe --check, pnpm dlx pkg-pr-new publish, node scripts/release-vscode.mts attach/publish-vsce/publish-ovsx | lint, format, type checking, lockfile/licence checks, cleanup, agenda generation, and release/publishing commands | other_kind |
| cm6-graphql | types:check, prepack | type checking and npm pack lifecycle hook | other_kind |
| codemirror-graphql | types:check | type checking | other_kind |
| graphiql-e2e | types:check | type checking | other_kind |
| @graphiql/plugin-code-exporter | types:check, postbuild | type checking and postbuild copy step | other_kind |
| @graphiql/plugin-collections | types:check | type checking | other_kind |
| @graphiql/plugin-doc-explorer | types:check | type checking | other_kind |
| @graphiql/plugin-history | types:check | type checking | other_kind |
| @graphiql/plugin-query-builder | types:check | type checking | other_kind |
| @graphiql/react | types:check | type checking | other_kind |
| @graphiql/toolkit | types:check | type checking | other_kind |
| graphiql | types:check | type checking | other_kind |
| graphql-language-service-cli | types:check | type checking | other_kind |
| graphql-language-service-server | types:check | type checking | other_kind |
| graphql-language-service | types:check, benchmark | type checking and benchmark script | other_kind |
| monaco-graphql | types:check | type checking | other_kind |
| vscode-graphql | types:check, vscode:prepublish, env:source | type checking, VS Code marketplace prepublish hook, and local .envrc shell helper | other_kind |
| vscode-graphql-execution | types:check | type checking | other_kind |
| vscode-graphql-syntax | types:check | type checking | other_kind |
| example-cm6-graphql-legacy-parcel | types:check | type checking | other_kind |
| example-cm6-graphql-parcel | types:check | type checking | other_kind |
| example-graphiql-nextjs | types:check | type checking | other_kind |
| example-monaco-graphql-nextjs | types:check | type checking | other_kind |
| netlify-function | Netlify site deployment and functions directory configuration | netlify.toml does not set a functions directory and deploy triggers/secrets live in Netlify's site settings outside the repository | outside_repository |
| example-monaco-graphql-webpack | Netlify OAuth provider setup for GitHub login | site_id 46a6b3c8-992f-4623-9a76-f1bd5d40505c and its GitHub OAuth app credentials live in Netlify's dashboard outside the repository | outside_repository |
