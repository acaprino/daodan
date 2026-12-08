# Electron Fiddle (`electron-fiddle`)

Written by `python tests/references/case_pages.py` from the references in `examples/electron-fiddle/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/electron/fiddle |
| commit | 3d6d12b2ee55b8e61a108d731adf25cde013d54f |
| licence | MIT |
| why | Yarn workspaces for an Electron Forge/Vite desktop editor and reusable Electron runtime installer. The app has isolated main, preload and React renderer entry points, generated EIPC document bindings, local settings, and unit and desktop end-to-end workflows. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 4 |
| flow steps | 12 |
| modules | 3 |
| entry points | 4 |
| routes joined to callers | 1 |
| external calls | 1 |
| stores | 2 |
| declared commands | 12 |
| proposed commands | 0 |
| environment variables | 5 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Electron Fiddle | altro |  |  | Desktop playground for creating, running, and packaging Electron experiments. | . | `[{"at": "packages/app/src/main/index.ts:63", "has": "await app.whenReady()"}]` |  |  |  |  |
| Fiddle desktop app | applicazione |  | Electron Fiddle | Electron app initializes the platform, settings and document windows. | packages/app/src/main/index.ts, packages/app/src/preload, packages/app/forge.config.ts | `[{"at": "packages/app/src/main/index.ts:63", "has": "await app.whenReady()"}]` |  |  |  |  |
| Fiddle editor | schermata |  | Electron Fiddle | React editor keeps model revisions in sync through generated EIPC calls. | packages/app/src/renderer, packages/app/src/ipc/fiddle.eipc | `[{"at": "packages/app/src/renderer/editor/models.ts:81", "has": "documentsApi.EditFile"}]` |  |  |  |  |
| Document service | funzionalità |  | Electron Fiddle | Main-process document service mediates edits and file operations. | packages/app/src/main/documents | `[{"at": "packages/app/src/main/documents/ipc.ts:25", "has": "EditFile:"}]` |  |  |  |  |
| Settings service | funzionalità |  | Electron Fiddle | Reads user settings from the application data directory. | packages/app/src/main/settings | `[{"at": "packages/app/src/main/settings/index.ts:61", "has": "settings.json"}]` |  |  |  |  |
| Electron version installer | funzionalità |  | Electron Fiddle | Installs a selected Electron version and atomically stages version-specific local artifacts. | packages/core/src, packages/app/src/main/versions | `[{"at": "packages/core/src/installer.ts:562", "has": "renameIntoPlace"}]` |  |  |  |  |
| Build and test automation | altro |  | Electron Fiddle | Generates source, runs unit tests and desktop end-to-end tests, and packages via Electron Forge. | .github/workflows, packages/app/e2e, vitest.config.ts, package.json | `[{"at": ".github/workflows/ci.yml:89", "has": "yarn test:e2e"}]` |  |  |  |  |
| Developer | attore | external |  | Starts Fiddle or edits a document in the desktop app. |  | `[{"at": "CONTRIBUTING.md:31", "has": "yarn start"}]` |  |  |  |  |
| Local application storage | filesystem | external |  | Holds the user's settings and version-specific Electron downloads. |  | `[{"at": "packages/app/src/main/settings/index.ts:61", "has": "settings.json"}]` |  |  |  |  |
| Electron binary distribution | servizio o API | external |  | Provides Electron binary archives through the Electron get library. |  | `[{"at": "packages/core/src/installer.ts:402", "has": "electronDownload(version"}]` | provider | Download requested Electron release binaries | Electron get library |  |
| Github Actions | servizio o API | external |  | Runs installation, generated-file, test and distribution workflows. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}]` | provider | CI and distribution automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Desktop editor startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Fiddle desktop app, Settings service, Local application storage, Document service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Launch the application |

**Effects**

| node | what |
| --- | --- |
| Document service | Document window startup initialized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Fiddle desktop app | Start the development desktop app | attiva | CONTRIBUTING.md:31 | yarn start |
| 2 | Fiddle desktop app | Settings service | Load settings from user data | chiama | packages/app/src/main/index.ts:71 | loadSettings() |
| 3 | Local application storage | Settings service | Read settings.json | legge | packages/app/src/main/settings/index.ts:61 | settings.json |
| 4 | Fiddle desktop app | Document service | Start document window lifecycle | chiama | packages/app/src/main/index.ts:122 | await startDocuments() |

### Editor text synchronization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Fiddle editor, Document service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Edit file text |

**Effects**

| node | what |
| --- | --- |
| Fiddle editor | Renderer receives the document edit revision |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Fiddle editor | Change a file in the Fiddle editor | attiva | packages/app/src/renderer/editor/models.ts:81 | documentsApi.EditFile |
| 2 | Fiddle editor | Document service | Send changed text and document revision through EIPC | chiama | packages/app/src/renderer/editor/models.ts:81 | documentsApi.EditFile(name, text, rev) |
| 3 | Document service | Fiddle editor | Return the updated document revision | trasferisce | packages/app/src/ipc/fiddle.eipc:132 | fiddleRev: number) -> number |

### Electron version installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Fiddle desktop app, Electron version installer, Electron binary distribution, Local application storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fiddle desktop app | Select an Electron runtime version |

**Effects**

| node | what |
| --- | --- |
| Local application storage | Selected binary staged in its version directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fiddle desktop app | Electron version installer | Install selected Electron version | chiama | packages/app/src/main/versions/service.ts:175 | installer.install(version |
| 2 | Electron version installer | Electron binary distribution | Request the matching Electron release binary | chiama | packages/core/src/installer.ts:402 | electronDownload(version |
| 3 | Electron version installer | Local application storage | Move the unpacked version into its cache location | scrive | packages/core/src/installer.ts:562 | renameIntoPlace(tmp, dir) |

### Continuous integration test execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, Fiddle desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI for eligible repository events |

**Effects**

| node | what |
| --- | --- |
| Build and test automation | Records test status on the platform matrix |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Install pinned workspace dependencies | attiva | .github/workflows/ci.yml:56 | yarn install --immutable |
| 2 | Build and test automation | Fiddle desktop app | Run end-to-end tests against a real app build | chiama | .github/workflows/ci.yml:89 | yarn test:e2e |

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
| npm-package | packages/app | packages/app/package.json |
| npm-package | packages/core | packages/core/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| electron-fiddle-monorepo | support | workspace |  | no | . | yarn | package.json | yarn.lock | typescript, javascript | yarn, vitest, typescript | Yarn workspace root: the scripts, lint and test configuration of the two packages. |
| electron-fiddle | module | app | webview | yes | packages/app | yarn | packages/app/package.json | yarn.lock | typescript, javascript | electron, react, vite, electron-forge, vitest | Electron Fiddle, the desktop app to write and run small Electron experiments. |
| @electron/fiddle-core | module | library |  | no | packages/core | yarn | packages/core/package.json | yarn.lock | typescript, javascript | node, vitest, @electron/get | Runs fiddles from anywhere, on any Electron release. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| workspace-member | electron-fiddle-monorepo | electron-fiddle | package.json:5 |  |
| workspace-member | electron-fiddle-monorepo | @electron/fiddle-core | package.json:5 |  |
| dependency | electron-fiddle | @electron/fiddle-core | packages/app/package.json:30 | workspace-dependency |

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Electron binary distribution | servizio o API | packages/core/src/installer.ts:402 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:1 | github.actions |

## 9. Entry points

### main

| module | at | symbol |
| --- | --- | --- |
| electron-fiddle | packages/app/src/main/index.ts:63 | packages/app/src/main/index.ts::main |
| electron-fiddle | packages/app/src/preload/index.ts:6 |  |

### test

| module | at |
| --- | --- |
| electron-fiddle | packages/app/e2e/vitest.config.mts |
| @electron/fiddle-core | packages/core/vitest.config.ts |

## 10. Routes and their callers

| method | path | caller | handler | at |
| --- | --- | --- | --- | --- |
| INVOKE | EditFile | packages/app/src/renderer/editor/models.ts:81 | packages/app/src/main/documents/ipc.ts:25 | packages/app/src/ipc/fiddle.eipc:132 |

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| SDK | Electron binary distribution | packages/core/src/installer.ts:402 | Download requested Electron binary |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| settings | JSON | packages/app/src/main/settings/index.ts:61 | packages/app/src/main/index.ts:71 | packages/app/src/main/settings/index.ts:126 |
| electron_versions | filesystem | packages/core/src/installer.ts:32 |  | packages/core/src/installer.ts:562 |

## 13. Configuration

| name | at |
| --- | --- |
| Node engine and Yarn package manager | package.json:8 |
| Electron Forge with Vite | packages/app/forge.config.ts:391 |
| Generated EIPC document contract | packages/app/src/ipc/fiddle.eipc:132 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | before | also_in | surface | targets | needs | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | corepack, enable | project | dichiarato | CONTRIBUTING.md:25 | corepack enable | Enable Corepack's Yarn shim if using Corepack. | not measured | yes |  |  |  |  |  |  |  |
| prepares |  |  | . | yarn, install, --immutable | ci | dichiarato | .github/workflows/ci.yml:56 | yarn install --immutable | Install workspace dependencies from the lockfile. The Electron postinstall downloads the app runtime. | not measured | yes |  |  |  |  |  |  |  |
| prepares |  |  | . | yarn, generate | ci | dichiarato | .github/workflows/ci.yml:62 | yarn generate | Generate EIPC bindings and locale catalogs. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | package.json:15 |  |  |  |  |  |
| starts |  | Fiddle desktop app | . | yarn, start | project | dichiarato | CONTRIBUTING.md:31 | yarn start | Start the Electron Forge development desktop app with Vite hot reload; the app script generates sources first. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | package.json:13, packages/app/package.json:18 | webview | electron-fiddle |  |  |  |
| starts |  | Fiddle desktop app | . | yarn, start:xvfb | project | dichiarato | package.json:14 | "start:xvfb" | Start the desktop app using a virtual display on Linux. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | packages/app/package.json:19 | webview | electron-fiddle | `{"tools": [{"name": "Xvfb", "at": "packages/app/tools/electron-run.mjs:65"}]}` |  |  |
| builds |  | Fiddle desktop app | . | yarn, package | project | dichiarato | package.json:29 | "package": | Package the app through Electron Forge in packages/app/out/. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}, {"root": ".", "argv": ["yarn", "generate"], "declared_in": ".github/workflows/ci.yml:62"}]` | CONTRIBUTING.md:43 |  | electron-fiddle |  |  |  |
| builds |  | Fiddle desktop app | . | yarn, make | project | dichiarato | package.json:30 | "make": | Build platform installers with Electron Forge in packages/app/out/. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}, {"root": ".", "argv": ["yarn", "generate"], "declared_in": ".github/workflows/ci.yml:62"}]` | CONTRIBUTING.md:43 |  | electron-fiddle |  |  |  |
| tests |  |  | . | yarn, test | ci | dichiarato | .github/workflows/ci.yml:79 | yarn test | Generate and run unit and component tests. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | package.json:24 |  | electron-fiddle, @electron/fiddle-core |  | vitest | unit |
| tests |  |  | . | yarn, test:watch | project | dichiarato | package.json:25 | "test:watch" | Run Vitest in watch mode. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}, {"root": ".", "argv": ["yarn", "generate"], "declared_in": ".github/workflows/ci.yml:62"}]` |  |  |  |  | vitest | unit |
| tests |  | Fiddle desktop app | . | yarn, test:e2e | ci | dichiarato | .github/workflows/ci.yml:89 | yarn test:e2e | Generate sources and run desktop end-to-end tests against a real Electron build. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | package.json:26 | webview | electron-fiddle | `{"tools": [{"name": "Xvfb on Linux unless an existing display is configured", "at": "packages/app/e2e/driver.ts:448"}]}` | vitest | ui |
| tests |  |  | . | yarn, i18n:test | ci | dichiarato | .github/workflows/ci.yml:71 | yarn i18n:test | Run tests of the translation maintenance script with Node's test runner. | not measured | yes | `[{"root": ".", "argv": ["yarn", "install", "--immutable"], "declared_in": ".github/workflows/ci.yml:56"}]` | packages/app/package.json:17 |  | electron-fiddle |  | node --test | unit |
| tests | @electron/fiddle-core |  | packages/core | yarn, test | project | dichiarato | packages/core/package.json:16 | "test": "vitest run" | Runs the Vitest tests of the package. | not measured |  |  |  |  |  |  | vitest | unit |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| FIDDLE_E2E_WORKERS | Overrides concurrent E2E spec workers with a positive integer. | no | no | packages/app/e2e/vitest.config.mts:11 | packages/app/e2e/vitest.config.mts:13 | electron-fiddle |
| FIDDLE_E2E_DISPLAY | Uses an existing X11 display instead of the driver's private Linux display. | no | no | packages/app/e2e/driver.ts:444 |  | electron-fiddle |
| FIDDLE_E2E_SKIP_BUILD | Reuses the previous end-to-end app build when set to 1. | no | no | packages/app/e2e/global-setup.ts:6 |  | electron-fiddle |
| FIDDLE_E2E_VERBOSE | Shows captured app output during end-to-end tests when set to 1. | no | no | packages/app/e2e/driver.ts:550 |  | electron-fiddle |
| FIDDLE_E2E_FOREGROUND | Lets macOS E2E test windows open in front when set to 1. | no | no | packages/app/e2e/driver.ts:413 |  | electron-fiddle |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Desktop permissions and execution policies | The reference models desktop editor, storage and build lifecycle. OS-level execution and access controls are outside its scope. |
| Optional GitHub integration | Dedicated integration code is in packages/app/src/main/github; account or authenticated publishing behavior is not measured. |

### Of the graph

| what | why |
| --- | --- |
| Desktop APIs are exposed through EIPC rather than HTTP | The app bootstraps preload bindings and registers per-document handlers. Only a representative editor invocation is shown. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| electron-fiddle | No dedicated debugger launch instruction is declared. | The development path is yarn start with Electron Forge and Vite hot reload. | no_debug |
|  | Optional distribution signing needs platform signing accounts and keys. | The documented signing setup is specific to packaging and external account configuration. | outside_repository |
| electron-fiddle | The repository also models CLI and automation tooling outside the desktop lifecycle. | The reference covers the local editor and build/test entry points, without execution or access-control workflows. | other_kind |
| electron-fiddle | Headless fiddle and automation entry points have inputs beyond the normal desktop start command. | The root package.json:27–28 exposes separate driver and fiddle scripts. The headless branch at packages/app/tools/electron-run.mjs:66 builds the main bundle and passes caller arguments to the app. | other_kind |
