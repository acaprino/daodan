# Ink package (`ink-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/ink-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/vadimdemedes/ink |
| commit | 011b1d1eea07ef16cfd0c2c8e1e8ef45ef03f098 |
| licence | MIT |
| why | React custom renderer for terminal interfaces. It covers Yoga layout, stream and raw keyboard lifecycles, headless string rendering, optional local React DevTools and PTY-backed CI coverage. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 17 |
| flows | 6 |
| flow steps | 28 |
| modules | 1 |
| entry points | 6 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 1 |
| declared commands | 9 |
| proposed commands | 2 |
| environment variables | 5 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ink package | applicazione |  |  | npm package exports a React renderer, components and hooks for terminal programs. | `[{"at": "package.json:4", "has": "React for CLI"}]` | . |  |  |  |  |
| Library API | funzionalità |  | Ink package | Exports mounted and headless rendering, components, accessibility, input, cursor and focus hooks. | `[{"at": "src/index.ts:2", "has": "export {default as render}"}]` | src/index.ts, src/render.ts, src/components, src/hooks |  |  |  |  |
| Consumer React application | attore | external |  | Caller provides a React tree and can handle terminal input or request exit. | `[{"at": "examples/use-input/use-input.tsx:41", "has": "render(<Robot />)"}]` |  |  |  |  |  |
| Interactive keyboard example | funzionalità |  | Ink package | Robot demo updates its coordinates on arrow keys and exits on q. | `[{"at": "examples/use-input/use-input.tsx:9", "has": "useInput((input, key)"}]` | examples/use-input |  |  |  |  |
| Mounted renderer | funzionalità |  | Ink package | Per-stream mount schedules commits, frame writes and terminal cleanup. Options choose streams, sync or concurrent scheduling, and terminal modes. | `[{"at": "src/ink.tsx:1269", "has": "render(node: ReactNode)"}]` | src/ink.tsx, src/stream.ts |  |  |  |  |
| Mounted instances by stdout | entità |  | Ink package | WeakMap keyed by the stdout object reuses a live renderer and drops it on unmount. | `[{"at": "src/instances.ts:9", "has": "new WeakMap<NodeJS.WritableStream, Ink>()"}]` | src/instances.ts |  |  |  |  |
| React reconciler | funzionalità |  | Ink package | Custom host configuration applies React commit operations to the internal terminal element tree. | `[{"at": "src/reconciler.ts:561", "has": "createReconciler(hostConfig)"}]` | src/reconciler.ts, src/dom.ts |  |  |  |  |
| Yoga layout | funzionalità |  | Ink package | Yoga computes element dimensions from terminal width, style and text measurements. | `[{"at": "src/ink.tsx:454", "has": "yogaNode.calculateLayout(undefined, undefined, Yoga.DIRECTION_LTR)"}]` | src/dom.ts, src/styles.ts, src/measure-text.ts |  |  |  |  |
| Terminal frame rendering | funzionalità |  | Ink package | Converts laid-out nodes into text frames and static output. Writes can be incremental; screen-reader output follows a separate renderer path. | `[{"at": "src/renderer.ts:99", "has": "renderNodeToOutput(node, output"}]` | src/renderer.ts, src/output.ts, src/render-node-to-output.ts, src/log-update.ts, src/line-update.ts |  |  |  |  |
| Terminal streams | dispositivo | external |  | Node streams deliver terminal input, frame output and resize events. A caller may substitute streams. | `[{"at": "src/render.ts:208", "has": "stdout = process.stdout"}]` |  |  |  |  |  |
| Keyboard and paste handling | funzionalità |  | Ink package | Enables raw stdin for subscribed handlers, parses keys and bracketed paste, routes focus, and dispatches input or paste events to hooks. | `[{"at": "src/components/App.tsx:386", "has": "stdin.addListener('readable', handleReadable)"}]` | src/components/App.tsx, src/input-parser.ts, src/parse-keypress.ts, src/hooks/use-input.ts, src/hooks/use-paste.ts |  |  |  |  |
| Headless string rendering | funzionalità |  | Ink package | Synchronously reconciles an isolated React tree and returns text for the requested width. | `[{"at": "src/render-to-string.ts:175", "has": "return staticOutput + output;"}]` | src/render-to-string.ts |  |  |  |  |
| Inspector bridge | funzionalità |  | Ink package | With DEV enabled and the optional peer installed, the bridge checks the local listener and shares its inspector connection among mounted instances. | `[{"at": "src/devtools.ts:30", "has": "const connectToDevTools"}]` | src/devtools.ts, src/is-devtools-reachable.ts |  |  |  |  |
| React DevTools | servizio o API | external |  | Optional local React DevTools GUI and listener. | `[{"at": "src/devtools.ts:38", "has": "new WebSocket('ws://localhost:8097')"}]` |  | piattaforma di integrazione | Inspect mounted React components during development | Local WebSocket on localhost:8097 |  |
| Package build | funzionalità |  | Ink package | TypeScript compiles src into build, the npm distribution directory. The prepare hook compiles on installation. | `[{"at": "package.json:20", "has": "\"prepare\": \"npm run build\""}]` | package.json, tsconfig.json |  |  |  |  |
| Node test suite | funzionalità |  | Ink package | Repository test task type-checks and lints, then runs the Node suite including render-to-string, package exports and PTY subprocess fixtures. | `[{"at": "package.json:21", "has": "--test-concurrency=1"}]` | test |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs the Ubuntu Node 22/24 matrix and the scheduled or manually triggered Windows Node 24 job. | `[{"at": ".github/workflows/test.yml:19", "has": "run: npm test"}]` |  | provider | Automated platform compatibility tests | GitHub Actions workflow | github.actions |

## 4. Flows

### Mount and refresh a terminal UI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Consumer React application, Library API, Mounted instances by stdout, Mounted renderer, React reconciler, Yoga layout, Terminal frame rendering, Terminal streams |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Consumer React application | Consumer calls render with a React component. |

**Effects**

| node | what |
| --- | --- |
| Terminal streams | Dynamic and static output are painted to stdout using the selected stream mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consumer React application | Library API | Caller-mounted React tree | chiama | examples/counter/counter.tsx:20 | render(<Counter />) |
| 2 | Mounted instances by stdout | Library API | Existing renderer for the supplied stdout | legge | src/render.ts:268 | instances.get(stdout) |
| 3 | Library API | Mounted instances by stdout | Cache the newly created mount by stdout | scrive | src/render.ts:272 | instances.set(stdout, newInstance) |
| 4 | Library API | Mounted renderer | Render the supplied tree | chiama | src/render.ts:233 | instance.render(node) |
| 5 | Mounted renderer | React reconciler | Update the host container | chiama | src/ink.tsx:1306 | reconciler.updateContainerSync(tree |
| 6 | React reconciler | Yoga layout | Compute layout on commit | attiva | src/reconciler.ts:287 | rootNode.onComputeLayout() |
| 7 | Yoga layout | Terminal frame rendering | Computed frame dimensions | trasferisce | src/renderer.ts:95 | node.yogaNode.getComputedWidth() |
| 8 | Terminal frame rendering | Terminal streams | Draw the frame on the output stream | scrive | src/ink.tsx:1065 | this.log(outputToRender) |

### Handle interactive terminal input

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Interactive keyboard example, Keyboard and paste handling, Terminal streams, Mounted renderer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Terminal streams | Input bytes arrive while an active handler owns raw-mode input. |

**Effects**

| node | what |
| --- | --- |
| Interactive keyboard example | Arrow keys update coordinates, and q requests unmount. Paste can be delivered separately to a paste hook. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Interactive keyboard example | Keyboard and paste handling | Register example keyboard handler | attiva | examples/use-input/use-input.tsx:9 | useInput((input, key) |
| 2 | Terminal streams | Keyboard and paste handling | Read terminal bytes | legge | src/components/App.tsx:362 | stdin.read() |
| 3 | Keyboard and paste handling | Interactive keyboard example | Deliver parsed key state to the subscribed handler | chiama | src/hooks/use-input.ts:255 | inputHandler(input, key) |
| 4 | Interactive keyboard example | Mounted renderer | Request exit on q | attiva | examples/use-input/use-input.tsx:11 | exit() |

### Resize an interactive terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware, tecnico |
| nodes | Terminal streams, Mounted renderer, Yoga layout, Terminal frame rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Terminal streams | The interactive output stream reports a change in size. |

**Effects**

| node | what |
| --- | --- |
| Terminal streams | The renderer redraws at the new size. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal streams | Mounted renderer | Output stream resize event | attiva | src/ink.tsx:710 | options.stdout.on('resize', this.resized) |
| 2 | Mounted renderer | Yoga layout | Use current terminal columns as layout width | chiama | src/ink.tsx:450 | getWindowSize(this.options.stdout).columns |
| 3 | Yoga layout | Terminal frame rendering | Updated layout dimensions | trasferisce | src/renderer.ts:96 | node.yogaNode.getComputedHeight() |
| 4 | Terminal frame rendering | Terminal streams | Update the terminal frame | scrive | src/ink.tsx:1065 | this.log(outputToRender) |

### Render a string without mounting a terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Consumer React application, Library API, Headless string rendering, React reconciler, Yoga layout, Terminal frame rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Consumer React application | Call the renderToString library function. |

**Effects**

| node | what |
| --- | --- |
| Consumer React application | Receives formatted text without needing a PTY. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consumer React application | Library API | Request text from a React element | chiama | test/render-to-string.tsx:20 | renderToString(<Text>Hello World</Text>) |
| 2 | Library API | Headless string rendering | Export the synchronous string renderer | trasferisce | src/index.ts:4 | export {default as renderToString} |
| 3 | Headless string rendering | React reconciler | Reconcile an isolated container synchronously | chiama | src/render-to-string.ts:134 | reconciler.updateContainerSync( |
| 4 | React reconciler | Yoga layout | Compute layout for the synchronous commit | attiva | src/reconciler.ts:287 | rootNode.onComputeLayout() |
| 5 | Yoga layout | Terminal frame rendering | Use computed dimensions for rendering | trasferisce | src/renderer.ts:95 | node.yogaNode.getComputedWidth() |
| 6 | Headless string rendering | Consumer React application | Return consolidated static and dynamic text | trasferisce | src/render-to-string.ts:175 | return staticOutput + output; |

### Inspect a mounted React tree

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Mounted renderer, Inspector bridge, React DevTools |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Mounted renderer | Start a consumer with DEV=true and the optional inspector peer installed. |

**Effects**

| node | what |
| --- | --- |
| React DevTools | Local React DevTools exchanges component inspection messages. The last unmount releases the connection. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mounted renderer | Inspector bridge | Opt-in bridge attaches after DEV mode injection | chiama | src/ink.tsx:702 | connectToDevTools?.() |
| 2 | Inspector bridge | React DevTools | Open the local websocket when a listener is reachable | chiama | src/devtools.ts:38 | new WebSocket('ws://localhost:8097') |
| 3 | Inspector bridge | React DevTools | Send React inspector protocol messages | trasferisce | src/devtools.ts:66 | socket.send(JSON.stringify({event, payload})) |

### Build and test the npm package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Package build, Node test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push and pull request run the Ubuntu matrix. Windows runs weekly or on workflow dispatch. |

**Effects**

| node | what |
| --- | --- |
| Node test suite | Unit, build-output, and terminal subprocess assertions report to CI. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Package build | Install package dependencies and run the prepare lifecycle | attiva | .github/workflows/test.yml:18 | run: npm install |
| 2 | Github Actions | Node test suite | Run the declared test script | attiva | .github/workflows/windows.yml:16 | run: npm test |
| 3 | Package build | Node test suite | Compiled exports consumed by package test assertions | trasferisce | test/build-output.ts:30 | package.json export paths resolve to existing files |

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

## 6. Modules

| name | root | tool | manifest | lockfile | languages | technologies |
| --- | --- | --- | --- | --- | --- | --- |
| ink | . | npm | package.json |  | typescript | typescript, node.js, npm, react, react-reconciler, yoga-layout, tsx, node-pty |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| React DevTools | servizio o API | src/devtools.ts:38 |  |
| Github Actions | servizio o API | .github/workflows/test.yml:1, .github/workflows/windows.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Render a mounted terminal tree | ink | src/index.ts:2 | src/index.ts::render |
| Render a tree to a string | ink | src/index.ts:4 | src/index.ts::renderToString |
| Interactive keyboard example | ink | examples/use-input/use-input.tsx:41 |  |

### test

| module | at |
| --- | --- |
| ink | test/render-to-string.tsx:19 |
| ink | test/build-output.ts:30 |
| ink | test/devtools.tsx:16 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| WebSocket | React DevTools | src/devtools.ts:38 | Connect to the local inspector on ws://localhost:8097 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Mounted instances by stdout | in-memory WeakMap | src/instances.ts:9 | src/render.ts:268 | src/render.ts:272, src/ink.tsx:1499 |

## 13. Configuration

| name | at |
| --- | --- |
| Node engine range | package.json:15 |
| Build export and declaration paths | package.json:9 |
| Emit path for compiled package | tsconfig.json:4 |
| Interactive default and stream support | src/ink.tsx:914 |
| Screen-reader option and env fallback | src/ink.tsx:576 |
| Optional inspector DEV flag | src/ink.tsx:700 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | also_in | needs | before | runner | surface | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | ink |  | . | npm, install | ci | dichiarato | .github/workflows/test.yml:18 | run: npm install | Install dependencies with npm. Its prepare lifecycle builds the package exports. | not measured | .github/workflows/windows.yml:15 | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}]}` |  |  |  |  |
| builds | ink |  | . | npm, run, build | project | dichiarato | package.json:19 | "build": "tsc" | Compile the TypeScript library into build for npm consumers. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` |  |  |  |
| builds | ink |  | . | npm, run, dev | project | dichiarato | package.json:18 | "dev": "tsc --watch" | Watch TypeScript sources and rebuild the package on changes. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` |  |  |  |
| tests | ink |  | . | npm, test | ci | dichiarato | .github/workflows/test.yml:19 | run: npm test | Type-check, lint and run the complete Node.js test suite with tsx. The runner loads test/test.env, uses one test at a time, and includes platform PTY fixtures and a local DevTools fixture. | not measured | .github/workflows/windows.yml:16, package.json:21 | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "node-pty and OS pseudoterminal support for subprocess fixtures", "at": "test/helpers/run.ts:9"}], "services": [{"name": "Local port 8097 available to exercise the DevTools fixture", "at": "test/devtools.tsx:18"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` | Node.js test runner (node --test) with tsx, preceded by TypeScript and XO |  |  |
| tests | ink |  | . | npm, run, typecheck | project | dichiarato | package.json:24 | "typecheck": "tsc --noEmit" | Check TypeScript types without emitting JavaScript. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` | TypeScript (tsc) |  |  |
| tests | ink |  | . | npm, run, lint | project | dichiarato | package.json:22 | "lint": "xo" | Run the repository XO source lint check. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` | XO |  |  |
| debug | ink | React DevTools | . | npm, run, inspect | project | dichiarato | package.json:27 | "inspect": "react-devtools" | Launch the standalone React DevTools helper. A target Ink process joins the listener only with DEV=true and the optional peer installed. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "React DevTools graphical session", "at": "package.json:27"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` |  | desktop |  |
| starts | ink |  | . | npm, run, example, examples/borders | project | dichiarato | readme.md:3248 | npm run example examples/borders | Runs the documented terminal border rendering example. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "POSIX-compatible npm script shell for inline variable assignment", "at": "package.json:25"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` |  | tui | yes |
| debug | ink | React DevTools | . | npx, react-devtools | project | dichiarato | readme.md:3084 | npx react-devtools | Launch the standalone React DevTools helper. A target Ink process joins the listener only with DEV=true and the optional peer installed. | not measured |  | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "React DevTools graphical session", "at": "package.json:27"}]}` | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` |  | desktop | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | rests_on | before | needs | surface | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | ink | Interactive keyboard example | . | npm, run, example, --, examples/use-input/index.ts | proposal | proposto | Start the sample terminal app. Arrow keys move the robot and q exits. | The package script declares a generic tsx launcher and the candidate supplies a concrete interactive example path. | not measured | package.json:25, examples/use-input/index.ts:1, examples/use-input/use-input.tsx:41 | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}]` | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "POSIX-compatible npm script shell for inline variable assignment", "at": "package.json:25"}], "devices": [{"name": "Terminal stdin that supports raw mode", "at": "src/components/App.tsx:392"}]}` | tui |  |
| debug | ink | Interactive keyboard example | . | npm, run, example, --, examples/use-input/index.ts | proposal | proposto | Start an example with the Ink inspector bridge enabled and attach to the already-running local DevTools listener. | The example runner and opt-in inspector are declared separately, so this record combines both for one concrete target process. | not measured | package.json:25, src/reconciler.ts:39, src/devtools.ts:38, examples/use-input/index.ts:1 | `[{"argv": ["npm", "install"], "root": ".", "declared_in": ".github/workflows/test.yml:18"}, {"argv": ["npm", "run", "inspect"], "root": ".", "declared_in": "package.json:27"}]` | `{"tools": [{"name": "Node.js >=22", "at": "package.json:15"}, {"name": "npm", "at": ".github/workflows/test.yml:18"}, {"name": "POSIX-compatible npm script shell for inline variable assignment", "at": "package.json:25"}, {"name": "react-devtools-core optional peer", "at": "src/reconciler.ts:44"}], "devices": [{"name": "Terminal stdin that supports raw mode", "at": "src/components/App.tsx:392"}], "env": [{"name": "DEV", "at": "src/reconciler.ts:39"}], "services": [{"name": "React DevTools listening locally on port 8097", "at": "src/devtools.ts:38"}]}` | tui | `{"DEV": "true"}` |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEV | Exact true opts into the local React DevTools bridge when its optional peer is installed. | no | no | src/reconciler.ts:39, src/ink.tsx:700 | src/reconciler.ts:39 | ink | debug |  |
| INK_SCREEN_READER | Exact true enables the terminal screen-reader output mode when the caller leaves the render option unset. | no | no | src/ink.tsx:578 | src/ink.tsx:576 | ink | starts |  |
| CI | The renderer uses CI detection with stdout TTY status for its default interactive mode. PTY test subprocesses default CI to false. | no | no | src/ink.tsx:914 | test/helpers/run.ts:22 | ink | tests, starts | `[{"where": "script", "how": "literal", "at": "test/helpers/run.ts:22"}]` |
| FORCE_COLOR | The Ubuntu test workflow requests color output for the Node test process. | no | no | .github/workflows/test.yml:21 |  | ink | tests | `[{"where": "ci", "how": "literal", "at": ".github/workflows/test.yml:21"}]` |
| NODE_NO_WARNINGS | The example and benchmark npm wrappers and PTY fixture helper suppress Node warnings for their child processes. | no | no | package.json:25, package.json:26, test/helpers/run.ts:25 |  | ink | tests, starts, debug | `[{"where": "script", "how": "literal", "at": "package.json:25"}, {"where": "script", "how": "literal", "at": "test/helpers/run.ts:25"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No standalone application environment or persistent business data | Consumers choose their own terminal components, streams and state; the repository contains runnable examples and test fixtures. |

### Of the graph

| what | why |
| --- | --- |
| No library inbound routes or managed data store | Ink exposes functions, React components and hooks. The mount registry is process-local and the optional inspector is an outbound development connection. |

### Of the commands

| what | why | class |
| --- | --- | --- |
| Standalone Ink application launch | The package exports a library. The repository has runnable sample programs via its generic example script. | not_started |
| Application account or credential setup | Rendering uses local process streams and the optional inspector connects locally. | no_login |
| Optional performance benchmarking | The package declares a tsx benchmark launcher with checked-in scenarios. Benchmark measurements are separate from CI test assertions. | other_kind |
