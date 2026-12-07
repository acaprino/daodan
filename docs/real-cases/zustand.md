# Vanilla store (`zustand`)

Written by `python tests/references/case_pages.py` from the references in `examples/zustand/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/pmndrs/zustand |
| commit | 5d66d53be80363b94491868b41325ea058fd16bb |
| licence | MIT |
| why | React state management library with an independent vanilla store and optional persistence middleware. The Vite examples are independent consumers of published versions. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 7 |
| flows | 3 |
| flow steps | 9 |
| modules | 3 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 1 |
| declared commands | 11 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | proof | members |
| --- | --- | --- | --- | --- | --- |
| Application developer | attore | external | Imports the package into a React app or starts a development example. | `[{"at": "README.md:24", "has": "npm install zustand"}]` |  |
| Vanilla store | funzionalità |  | Stores state and notifies listeners after an actual change. | `[{"at": "src/vanilla.ts:79", "has": "listeners.forEach("}]` | src/vanilla.ts |
| React binding | funzionalità |  | Subscribes React to a selected slice of the vanilla store. | `[{"at": "src/react.ts:30", "has": "React.useSyncExternalStore("}]` | src/react.ts |
| Persistence middleware | funzionalità |  | Writes versioned state and rehydrates through the configured storage. | `[{"at": "src/middleware/persist.ts:212", "has": "setItem(options.name"}]` | src/middleware/persist.ts |
| Application storage | filesystem | external | Storage interface provided by the consuming application. | `[{"at": "src/middleware/persist.ts:259", "has": "storage.getItem.bind(storage)"}]` |  |
| Vite demo | schermata |  | Interactive demo served by its own Vite package. | `[{"at": "examples/demo/package.json:7", "has": "vite"}]` | examples/demo |
| Vite starter | schermata |  | Small React starter served by a separate Vite dev command. | `[{"at": "examples/starter/README.md:15", "has": "pnpm dev"}]` | examples/starter |

## 4. Flows

### Update a subscribed React component

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Vanilla store, React binding |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Changes application state. |

**Effects**

| node | what |
| --- | --- |
| React binding | React re-reads the selected snapshot for the component. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Vanilla store | Update the store through setState | scrive | src/vanilla.ts:66 | const setState |
| 2 | Vanilla store | React binding | Notify listeners of the changed state | attiva | src/vanilla.ts:79 | listeners.forEach( |
| 3 | Vanilla store | React binding | Read the selected snapshot | legge | src/react.ts:32 | selector(api.getState()) |

### Persist and hydrate application state

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Persistence middleware, Application storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Uses the persist middleware for the application store. |

**Effects**

| node | what |
| --- | --- |
| Application storage | Reuses the stored state across store creation. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Persistence middleware | Wrap store updates to persist the new state | attiva | src/middleware/persist.ts:220 | api.setState = |
| 2 | Persistence middleware | Application storage | Write the selected state under the configured key | scrive | src/middleware/persist.ts:212 | setItem(options.name |
| 3 | Application storage | Persistence middleware | Read state on hydration | legge | src/middleware/persist.ts:259 | storage.getItem.bind(storage) |

### Start a local browser example

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Application developer, Vite demo, Vite starter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application developer | Chooses one of the checked-in Vite examples. |

**Effects**

| node | what |
| --- | --- |
| Vite demo | Serves the independent demo for the browser. |
| Vite starter | Serves the starter and its counter component. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Vite demo | Start the large demo development server | attiva | examples/demo/package.json:7 | vite |
| 2 | Application developer | Vite starter | Start the small starter development server | attiva | examples/starter/README.md:15 | pnpm dev |
| 3 | Application developer | Vite starter | Increment the starter counter with its subscribed handler | chiama | examples/starter/src/index.tsx:28 | onClick={inc} |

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
| npm-package | examples/demo | examples/demo/package.json |
| npm-package | examples/starter | examples/starter/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zustand | library | . | pnpm | package.json | pnpm-lock.yaml | typescript | React, Rollup, Vitest, pnpm | no | State management library for React, with a vanilla store and optional middleware such as persistence. |
| zustand-demo | web | examples/demo | pnpm | examples/demo/package.json |  | javascript, typescript | React, Vite | yes | Vite and React demo page of Zustand, with a 3D scene and the code snippets. |
| zustand-starter | web | examples/starter | pnpm | examples/starter/package.json |  | javascript, typescript | React, Vite | yes | Vite and React starter example: a counter kept in a Zustand store. |

## 7. Edges between modules

None.

## 8. External services and projects

None.

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| React store hook | zustand | src/react.ts:30 |
| Demo browser entry | zustand-demo | examples/demo/src/main.jsx:6 |
| Starter browser entry | zustand-starter | examples/starter/src/index.tsx |

### test

| name | module | at |
| --- | --- | --- |
| Selector re-render test | zustand | tests/basic.test.tsx:131 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Application storage | caller-selected storage | src/middleware/persist.ts:195 | src/middleware/persist.ts:259 | src/middleware/persist.ts:212 |

## 13. Configuration

| name | at |
| --- | --- |
| Build export targets | rollup.config.mjs |
| Browser examples use Vite defaults | examples/starter/vite.config.ts:5 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | before | runner | surface | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | zustand |  | . | npm, install, zustand | project | dichiarato | README.md:24 | npm install zustand | Installs the published package from a separate consumer app. | not measured | yes |  |  |  |  |
| prepares | zustand |  | . | pnpm, install | ci | dichiarato | .github/workflows/test.yml:24 | pnpm install | Installs the root development dependencies. | not measured |  |  |  |  |  |
| builds | zustand |  | . | pnpm, run, build | ci | dichiarato | .github/workflows/test.yml:29 | pnpm run build | Builds root package entry points and emits the distributions. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/test.yml:24"}]` |  |  |  |
| builds | zustand |  | . | pnpm, run, build-watch | project | dichiarato | CONTRIBUTING.md:61 | pnpm run build-watch | Watches changes and rebuilds the library Rollup targets. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/test.yml:24"}]` |  |  |  |
| tests | zustand |  | . | pnpm, run, test | project | dichiarato | CONTRIBUTING.md:62 | pnpm run test | Runs the contributor's combined checks and Vitest suite. | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/test.yml:24"}]` | Vitest |  |  |
| tests | zustand |  | . | pnpm, run, test:spec | ci | dichiarato | .github/workflows/test.yml:28 | pnpm run test:spec | Runs the isolated Vitest suite. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/test.yml:24"}]` | Vitest |  |  |
| prepares | zustand-starter |  | examples/starter | pnpm, install | project | dichiarato | examples/starter/README.md:12 | pnpm install | Installs the starter's own dependencies; its Zustand comes from the registry. | not measured | yes |  |  |  |  |
| starts | zustand-starter | Vite starter | examples/starter | pnpm, dev | project | dichiarato | examples/starter/README.md:15 | pnpm dev | Starts the starter Vite development server. | not measured | yes | `[{"root": "examples/starter", "argv": ["pnpm", "install"], "declared_in": "examples/starter/README.md:12"}]` |  | web |  |
| builds | zustand-starter |  | examples/starter | pnpm, run, build | project | dichiarato | examples/starter/package.json:8 | tsc && vite build | Type-checks and builds the starter browser application. | not measured |  |  |  |  |  |
| starts | zustand-demo | Vite demo | examples/demo | pnpm, run, dev | project | dichiarato | examples/demo/package.json:7 | vite | Starts the independent Vite demo app. | not measured |  |  |  | web | Install the example's own dependencies first. |
| builds | zustand-demo |  | examples/demo | pnpm, run, build | project | dichiarato | examples/demo/package.json:8 | vite build | Builds the full browser demo. | not measured |  |  |  |  |  |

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
| Repository has no docs server package. | Local preview is provided by the separate pmndrs/docs repository documented in CONTRIBUTING.md. |

### Of the graph

| what | why |
| --- | --- |
| Repository has no docs server package. | Local preview is provided by the separate pmndrs/docs repository documented in CONTRIBUTING.md. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Local documentation server | CONTRIBUTING.md:81 delegates docs hosting to the separate pmndrs/docs repository. | outside_repository |
| zustand | The root library is not started on its own. | The package is imported into applications; the two Vite examples start independently. | not_started |
| zustand-demo | The demo has no tests. | No test file under examples/demo and no test script in its package.json. | no_tests |
| zustand-starter | The starter has no tests. | No test file under examples/starter and no test script in its package.json. | no_tests |
