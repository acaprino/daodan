# tailwind-merge (`tailwind-merge`)

Written by `python tests/references/case_pages.py` from the references in `examples/tailwind-merge/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dcastil/tailwind-merge |
| commit | 583baa23a75e6ccd6bc3982379657bdf41668e53 |
| licence | MIT |
| why | Tailwind CSS class conflict merger with Vite and Next.js plugins and CI gates for built and packed npm package artifacts. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 1 |
| flow steps | 3 |
| modules | 7 |
| entry points | 7 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 13 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tailwind-merge | altro |  |  | Utility to merge Tailwind CSS classes without style conflicts and framework plugins. | . | `[{"at": "packages/tailwind-merge/src/lib/tw-merge.ts:4", "has": "createTailwindMerge(getDefaultConfig)"}]` |  |  |  |  |
| Library consumer | attore | external |  | Combines Tailwind CSS class strings in an application. |  | `[{"at": "README.md:19", "has": "twMerge('px-2"}]` |  |  |  |  |
| twMerge library API | funzionalità |  | tailwind-merge | Exports twMerge using the default Tailwind class configuration. | packages/tailwind-merge/src/lib/tw-merge.ts, packages/tailwind-merge/src/lib/create-tailwind-merge.ts | `[{"at": "packages/tailwind-merge/src/lib/tw-merge.ts:4", "has": "createTailwindMerge(getDefaultConfig)"}]` |  |  |  |  |
| Conflict resolution | funzionalità |  | tailwind-merge | Scans the class list from right to left, omitting conflicting earlier classes. | packages/tailwind-merge/src/lib/merge-classlist.ts | `[{"at": "packages/tailwind-merge/src/lib/merge-classlist.ts:97", "has": "classGroupsInConflict.indexOf(classId)"}]` |  |  |  |  |
| Vite integration | funzionalità |  | tailwind-merge | Resolves the runtime import as a generated virtual module under Vite. | packages/vite/src | `[{"at": "packages/vite/src/index.ts:344", "has": "async resolveId(source)"}]` |  |  |  |  |
| Next.js integration | funzionalità |  | tailwind-merge | Registers a loader that replaces the runtime module for the Next.js consumer. | packages/next/src | `[{"at": "packages/next/src/loader.ts:32", "has": "function tailwindMergeLoader"}]` |  |  |  |  |
| Plugin runtime generation | funzionalità |  | tailwind-merge | Shared core and configurator generate the project-specific merge runtime. | packages/plugin-core/src, packages/configurator/src | `[{"at": "packages/vite/src/index.ts:11", "has": "from '@tailwind-merge/plugin-core'"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Builds packages and runs export gates in GitHub Actions. |  | `[{"at": ".github/workflows/test.yml:37", "has": "test:exports"}]` | github.actions | provider | continuous integration | repository events |
| Built package checks | altro |  | tailwind-merge | Checks library output and plugin package tarballs against consumer import and build expectations. | .github/workflows/test.yml, packages/tailwind-merge/scripts, packages/vite/scripts, packages/next/scripts | `[{"at": ".github/workflows/test.yml:37", "has": "test:exports"}]` |  |  |  |  |

## 4. Flows

### Resolve conflicting utility classes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Library consumer, twMerge library API, Conflict resolution |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Library consumer | Calls twMerge with a set of Tailwind class strings. |

**Effects**

| node | what |
| --- | --- |
| twMerge library API | Returns the surviving class string, for example h-min from h-10 h-min. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library consumer | twMerge library API | Input class strings | chiama | README.md:19 | twMerge('px-2 |
| 2 | twMerge library API | Conflict resolution | Joined class list and configured conflict groups | chiama | packages/tailwind-merge/src/lib/create-tailwind-merge.ts:41 | mergeClassList(classList, configUtils) |
| 3 | Conflict resolution | twMerge library API | Class list with earlier conflicts removed | trasferisce | packages/tailwind-merge/src/lib/merge-classlist.ts:97 | classGroupsInConflict.indexOf(classId) |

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

| name | path | manifest |
| --- | --- | --- |
| tailwind-merge-monorepo | . | package.json |
| metrics-report-action | .github/actions/metrics-report | .github/actions/metrics-report/package.json |
| @tailwind-merge/configurator | packages/configurator | packages/configurator/package.json |
| @tailwind-merge/next | packages/next | packages/next/package.json |
| @tailwind-merge/plugin-core | packages/plugin-core | packages/plugin-core/package.json |
| tailwind-merge | packages/tailwind-merge | packages/tailwind-merge/package.json |
| @tailwind-merge/vite | packages/vite | packages/vite/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tailwind-merge-monorepo | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml | typescript | `[{"tool": "pnpm", "version": "12.21.0", "declared_in": "package.json:23"}, {"tool": "node", "version": ">=22.18.0", "declared_in": "package.json:27"}]` | pnpm, Vitest | pnpm workspace root that aggregates the packages' Vitest suites, lint and type checks. |
| metrics-report-action | support | tooling |  | no | .github/actions/metrics-report | pnpm | .github/actions/metrics-report/package.json | pnpm-lock.yaml | javascript |  | Node.js, Github Actions | Local GitHub Action that measures the bundle size of the packages and reports it on pull requests. |
| @tailwind-merge/configurator | module | library |  | no | packages/configurator | pnpm | packages/configurator/package.json | pnpm-lock.yaml | typescript |  | TypeScript | Library that generates a project-specific tailwind-merge setup from a Tailwind CSS v4 entrypoint. |
| @tailwind-merge/next | module | plugin |  | no | packages/next | pnpm | packages/next/package.json | pnpm-lock.yaml | typescript |  | TypeScript, Next.js, tsdown | Next.js plugin that generates a project-optimized twMerge from the project's Tailwind CSS. |
| @tailwind-merge/plugin-core | module | library |  | no | packages/plugin-core | pnpm | packages/plugin-core/package.json | pnpm-lock.yaml | typescript |  | TypeScript | Shared core of the bundler plugins: Tailwind CSS root discovery, runtime-module generation and the watching generation session. |
| tailwind-merge | module | library |  | no | packages/tailwind-merge | pnpm | packages/tailwind-merge/package.json | pnpm-lock.yaml | typescript |  | TypeScript, Rollup | Library that merges Tailwind CSS classes without style conflicts. |
| @tailwind-merge/vite | module | plugin |  | no | packages/vite | pnpm | packages/vite/package.json | pnpm-lock.yaml | typescript |  | TypeScript, Vite, tsdown | Vite plugin that generates a project-optimized twMerge from the project's Tailwind CSS. |

## 7. Edges between modules

| kind | from | to | at | scope | via |
| --- | --- | --- | --- | --- | --- |
| dependency | @tailwind-merge/configurator | tailwind-merge | packages/configurator/package.json | dev | depends_on |
| dependency | @tailwind-merge/next | tailwind-merge | packages/next/package.json | runtime | depends_on |
| dependency | @tailwind-merge/next | @tailwind-merge/configurator | packages/next/package.json | dev | depends_on |
| dependency | @tailwind-merge/next | @tailwind-merge/plugin-core | packages/next/package.json | dev | depends_on |
| dependency | @tailwind-merge/plugin-core | @tailwind-merge/configurator | packages/plugin-core/package.json | runtime | depends_on |
| dependency | @tailwind-merge/plugin-core | tailwind-merge | packages/plugin-core/package.json | dev | depends_on |
| dependency | @tailwind-merge/vite | tailwind-merge | packages/vite/package.json | runtime | depends_on |
| dependency | @tailwind-merge/vite | @tailwind-merge/configurator | packages/vite/package.json | dev | depends_on |
| dependency | @tailwind-merge/vite | @tailwind-merge/plugin-core | packages/vite/package.json | dev | depends_on |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/test.yml:37 | github.actions |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| tailwind-merge | packages/tailwind-merge/src/lib/tw-merge.ts::twMerge | packages/tailwind-merge/src/lib/tw-merge.ts:4 |

### plugin

| module | symbol | at |
| --- | --- | --- |
| @tailwind-merge/vite | packages/vite/src/index.ts::tailwindMerge | packages/vite/src/index.ts:69 |
| @tailwind-merge/next | packages/next/src/index.ts::withTailwindMerge | packages/next/src/index.ts:38 |
| @tailwind-merge/next | packages/next/src/loader.ts::tailwindMergeLoader | packages/next/src/loader.ts:32 |

### test

| name | module | at |
| --- | --- | --- |
| Merge common conflicting utilities | tailwind-merge | packages/tailwind-merge/tests/tw-merge.test.ts:7 |
| Packed tarball tests | @tailwind-merge/vite | packages/vite/package.json:51 |
| Packed tarball tests | @tailwind-merge/next | packages/next/package.json:44 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Defines the workspace package globs and shared dependency catalog. | pnpm-workspace.yaml:1 |
| The exported helper joins the input before applying its class configuration. | packages/tailwind-merge/src/lib/create-tailwind-merge.ts:49 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | runner | scope | note | targets | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/test.yml:24 | pnpm install --frozen-lockfile | Installs workspace dependencies using the tracked lockfile. | not measured | yes |  |  |  |  |  |
| tests |  | . | pnpm, test | ci | dichiarato | .github/workflows/test.yml:27 | pnpm test | Runs the Vitest suite once with coverage. | not measured | yes | vitest | integration | Distinct from the built export and tarball checks. | @tailwind-merge/configurator, @tailwind-merge/next, @tailwind-merge/plugin-core, tailwind-merge, @tailwind-merge/vite |  |
| builds | tailwind-merge | . | pnpm, --filter, tailwind-merge, build | ci | dichiarato | .github/workflows/test.yml:28 | pnpm --filter tailwind-merge build | Builds published library bundles with Rollup. | not measured |  |  |  |  |  |  |
| builds | @tailwind-merge/vite | . | pnpm, --filter, @tailwind-merge/vite, build | ci | dichiarato | .github/workflows/test.yml:36 | pnpm --filter @tailwind-merge/vite build | Builds the plugin and bundled shared internals with tsdown. | not measured |  |  |  |  |  |  |
| builds | @tailwind-merge/next | . | pnpm, --filter, @tailwind-merge/next, build | ci | dichiarato | .github/workflows/test.yml:39 | pnpm --filter @tailwind-merge/next build | Builds the plugin and bundled shared internals with tsdown. | not measured |  |  |  |  |  |  |
| tests | tailwind-merge | . | pnpm, --filter, tailwind-merge, test:exports | ci | dichiarato | .github/workflows/test.yml:34 | pnpm --filter tailwind-merge test:exports | Checks the built CommonJS, ESM and ES5 exports and type compatibility. | not measured |  | Node and TypeScript | integration |  |  | `[{"root": ".", "argv": ["pnpm", "--filter", "tailwind-merge", "build"], "declared_in": ".github/workflows/test.yml:28"}]` |
| tests | @tailwind-merge/vite | . | pnpm, --filter, @tailwind-merge/vite, test:exports | ci | dichiarato | .github/workflows/test.yml:37 | pnpm --filter @tailwind-merge/vite test:exports | Checks the packed Vite plugin layout, consumer imports, generated runtime and types. | not measured |  | Node packed-package checks | integration | The test invokes pnpm pack and extracts the artifact into a temporary consumer layout. |  | `[{"root": ".", "argv": ["pnpm", "--filter", "tailwind-merge", "build"], "declared_in": ".github/workflows/test.yml:28"}, {"root": ".", "argv": ["pnpm", "--filter", "@tailwind-merge/vite", "build"], "declared_in": ".github/workflows/test.yml:36"}]` |
| tests | @tailwind-merge/next | . | pnpm, --filter, @tailwind-merge/next, test:exports | ci | dichiarato | .github/workflows/test.yml:40 | pnpm --filter @tailwind-merge/next test:exports | Checks the packed Next.js plugin layout, runtime and loader exports, a consumer next build, and types. | not measured |  | Node packed-package checks | integration | The test invokes pnpm pack and extracts the artifact into a temporary consumer layout. |  | `[{"root": ".", "argv": ["pnpm", "--filter", "tailwind-merge", "build"], "declared_in": ".github/workflows/test.yml:28"}, {"root": ".", "argv": ["pnpm", "--filter", "@tailwind-merge/next", "build"], "declared_in": ".github/workflows/test.yml:39"}]` |
| tests | @tailwind-merge/configurator | packages/configurator | pnpm, test | project | dichiarato | packages/configurator/package.json:14 | "test": "vitest --no-watch" | Runs the Vitest suite of @tailwind-merge/configurator. | not measured |  | vitest | unit |  |  |  |
| tests | @tailwind-merge/next | packages/next | pnpm, test | project | dichiarato | packages/next/package.json:41 | "test": "vitest --no-watch" | Runs the Vitest suite of @tailwind-merge/next. | not measured |  | vitest | unit |  |  |  |
| tests | @tailwind-merge/plugin-core | packages/plugin-core | pnpm, test | project | dichiarato | packages/plugin-core/package.json:14 | "test": "vitest --no-watch" | Runs the Vitest suite of @tailwind-merge/plugin-core. | not measured |  | vitest | unit |  |  |  |
| tests | tailwind-merge | packages/tailwind-merge | pnpm, test | project | dichiarato | packages/tailwind-merge/package.json:62 | "test": "vitest --no-watch" | Runs the Vitest suite of tailwind-merge. | not measured |  | vitest | unit |  |  |  |
| tests | @tailwind-merge/vite | packages/vite | pnpm, test | project | dichiarato | packages/vite/package.json:48 | "test": "vitest --no-watch" | Runs the Vitest suite of @tailwind-merge/vite. | not measured |  | vitest | unit |  |  |  |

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
| Representative library merge and integration entry points | Vite and Next.js plugins are consumed by host projects. Nested Next.js fixtures are test inputs outside the pnpm workspace member list. |

### Of the graph

| what | why |
| --- | --- |
| Representative library merge and integration entry points | Vite and Next.js plugins are consumed by host projects. Nested Next.js fixtures are test inputs outside the pnpm workspace member list. |

### Of the commands

None.
