# Pot desktop (`pot-desktop`)

Written by `python tests/references/case_pages.py` from the references in `examples/pot-desktop/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/pot-app/pot-desktop |
| commit | 594d32ede96acd106b0256deaa8bb440ffcdff40 |
| licence | GPL-3.0-only |
| why | Tauri utility with multiple React webviews, screenshot IPC, native and web OCR adapters, and a loopback integration server. The documented Tauri launch starts both the Vite frontend and the Rust shell. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 5 |
| flow steps | 9 |
| modules | 2 |
| entry points | 4 |
| routes joined to callers | 10 |
| external calls | 2 |
| stores | 1 |
| declared commands | 8 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pot desktop | applicazione |  |  | Hosts React windows, native integrations and the loopback API. | `[{"at": "src-tauri/src/main.rs:44", "has": "fn main()"}]` | src, src-tauri/src |  |  |  |
| Translation window | schermata |  | Pot desktop | Renders translation controls, service results and window settings. | `[{"at": "src/window/Translate/index.jsx:303", "has": "translateServiceInstanceList.map("}]` | src/window/Translate |  |  |  |
| Screenshot overlay | schermata |  | Pot desktop | Collects a rectangle and sends the coordinates to the Rust host. | `[{"at": "src/window/Screenshot/index.jsx:92", "has": "invoke('cut_image'"}]` | src/window/Screenshot |  |  |  |
| Native commands | funzionalità |  | Pot desktop | Tauri command handlers for screenshot and operating system integrations. | `[{"at": "src-tauri/src/main.rs:130", "has": "tauri::generate_handler!"}]` | src-tauri/src/cmd.rs, src-tauri/src/screenshot.rs, src-tauri/src/system_ocr.rs |  |  |  |
| Desktop user | attore | external |  | Starts the utility, selects content or invokes a shortcut. | `[{"at": "README_EN.md:450", "has": "pnpm tauri dev"}]` |  |  |  |  |
| Local integration client | attore | external |  | Calls the documented interface from the same machine. | `[{"at": "README_EN.md:317", "has": "/selection_translate"}]` |  |  |  |  |
| Local integration endpoint | funzionalità |  | Pot desktop | Dispatches local requests to the native window functions. | `[{"at": "src-tauri/src/server.rs:17", "has": "127.0.0.1:{port}"}]` | src-tauri/src/server.rs |  |  |  |
| Lingva translation | servizio o API | external |  | Optional remote translation backend selected in the UI. | `[{"at": "src/services/translate/lingva/index.jsx:6", "has": "await fetch("}]` |  | provider | translation | HTTPS |
| System OCR engine | servizio o API | external |  | Native or OS-provided OCR through platform adapters. | `[{"at": "src-tauri/src/system_ocr.rs:46", "has": "RecognizeAsync"}]` |  | provider | native OCR | platform API |

## 4. Flows

### Start development desktop

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Desktop user, Pot desktop, Local integration endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop user | Runs the documented Tauri dev command. |

**Effects**

| node | what |
| --- | --- |
| Local integration endpoint | Starts the configurable loopback integration listener. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Pot desktop | Launch the native program with Vite assets | attiva | README_EN.md:450 | pnpm tauri dev |
| 2 | Pot desktop | Local integration endpoint | Start the local HTTP server | attiva | src-tauri/src/main.rs:91 | start_server() |

### Crop a screen selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Screenshot overlay, Native commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Finishes choosing the capture region. |

**Effects**

| node | what |
| --- | --- |
| Native commands | Native handler receives crop coordinates. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Screenshot overlay | Selection delivers crop dimensions | attiva | src/window/Screenshot/index.jsx:92 | { left, top, width, height } |
| 2 | Screenshot overlay | Native commands | Request the Tauri crop operation | chiama | src/window/Screenshot/index.jsx:92 | invoke('cut_image' |

### Recognize text with system OCR

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Translation window, Native commands, System OCR engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | Runs the selected system recognition provider. |

**Effects**

| node | what |
| --- | --- |
| System OCR engine | Runs the selected platform's local OCR implementation. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation window | Native commands | Forward to native system OCR with a platform language tag | chiama | src/services/recognize/system/index.jsx:98 | invoke('system_ocr' |
| 2 | Native commands | System OCR engine | On Windows, recognize the cached cropped bitmap | chiama | src-tauri/src/system_ocr.rs:46 | RecognizeAsync(&bitmap) |

### Open translation from a local integration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Local integration client, Local integration endpoint, Translation window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Local integration client | A local program requests translation of the selected text. |

**Effects**

| node | what |
| --- | --- |
| Translation window | Opens the translation window with the selected input. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local integration client | Local integration endpoint | Dispatch the documented local route | chiama | src-tauri/src/server.rs:40 | /selection_translate |
| 2 | Local integration endpoint | Translation window | Open selection translation | attiva | src-tauri/src/server.rs:65 | selection_translate() |

### Translate with the Lingva adapter

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Translation window, Lingva translation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | Invokes the selected Lingva translation provider. |

**Effects**

| node | what |
| --- | --- |
| Lingva translation | Submits input text and language codes through the provider adapter. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation window | Lingva translation | Request translation using the encoded text | chiama | src/services/translate/lingva/index.jsx:6 | await fetch( |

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
| cargo-package | src-tauri | src-tauri/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pot-webview | module | app | webview | yes | . | pnpm | package.json | pnpm-lock.yaml | javascript, typescript | React, Vite, Tauri webview, Tesseract.js | React and Vite front end of Pot, shown in the Tauri window. |
| pot-native | module | app | webview | yes | src-tauri | cargo | src-tauri/Cargo.toml | src-tauri/Cargo.lock | rust | Tauri, tiny_http, screenshots | Tauri shell of Pot: the native window, its local HTTP server and screenshots. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| assets | pot-native | pot-webview | src-tauri/tauri.conf.json:6 | bundles |

## 8. External services and projects

| name | type | used_by |
| --- | --- | --- |
| Lingva translation | servizio o API | src/services/translate/lingva/index.jsx:6 |
| System OCR engine | servizio o API | src-tauri/src/system_ocr.rs:46 |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Native desktop host | pot-native | src-tauri/src/main.rs:44 | src-tauri/src/main.rs::main |
| React webview bootstrap | pot-webview | src/main.jsx:20 |  |

### server

| name | module | at | port | port_in |
| --- | --- | --- | --- | --- |
| Configurable loopback HTTP API | pot-native | src-tauri/src/server.rs:17 | 60828 | src-tauri/src/server.rs:12 |
| Vite development assets | pot-webview | vite.config.js:14 | 1420 | vite.config.js:14 |

## 10. Routes and their callers

| method | path | at | handler | caller |
| --- | --- | --- | --- | --- |
| ANY | / | src-tauri/src/server.rs:37 | src-tauri/src/server.rs:57 |  |
| ANY | /config | src-tauri/src/server.rs:38 | src-tauri/src/server.rs:52 |  |
| ANY | /translate | src-tauri/src/server.rs:39 | src-tauri/src/server.rs:57 |  |
| ANY | /selection_translate | src-tauri/src/server.rs:40 | src-tauri/src/server.rs:64 |  |
| ANY | /input_translate | src-tauri/src/server.rs:41 | src-tauri/src/server.rs:69 |  |
| ANY | /ocr_recognize | src-tauri/src/server.rs:42 | src-tauri/src/server.rs:74 |  |
| ANY | /ocr_translate | src-tauri/src/server.rs:43 | src-tauri/src/server.rs:83 |  |
| INVOKE | cut_image | src-tauri/src/main.rs:133 | src-tauri/src/cmd.rs:24 | src/window/Screenshot/index.jsx:92 |
| INVOKE | screenshot | src-tauri/src/main.rs:144 | src-tauri/src/screenshot.rs:4 | src/window/Screenshot/index.jsx:24 |
| INVOKE | system_ocr | src-tauri/src/main.rs:136 | src-tauri/src/system_ocr.rs:5 | src/services/recognize/system/index.jsx:98 |

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| HTTPS | Lingva translation | Translate text with source and target languages. | src/services/translate/lingva/index.jsx:6 | src/services/translate/lingva/index.jsx:6 |
| Windows OCR API | System OCR engine | Recognize a cropped bitmap with the selected language. | src-tauri/src/system_ocr.rs:46 | src-tauri/src/system_ocr.rs:46 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Pot config | JSON file | src-tauri/src/config.rs:14 | src-tauri/src/config.rs:18 | src-tauri/src/config.rs:49 |

## 13. Configuration

| name | at |
| --- | --- |
| Tauri frontend development URL | src-tauri/tauri.conf.json:5 |
| Loopback port persisted in application settings | src-tauri/src/server.rs:10 |
| Vite development port | vite.config.js:14 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | whole_system | note | surface | before | interactive | port | port_in | targets | needs | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | pot-webview |  | . | pnpm, install | project | dichiarato | README_EN.md:438 | pnpm install | Installs the JavaScript dependencies needed by the webview and Tauri CLI. | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | sudo, apt-get, install, -y, libgtk-3-dev, libwebkit2gtk-4.0-dev, libayatana-appindicator3-dev, librsvg2-dev, patchelf, libxdo-dev, libxcb1, libxrandr2, libdbus-1-3 | project | dichiarato | README_EN.md:444 | sudo apt-get install -y | Installs the documented Linux native build and windowing dependencies. | not measured | yes | yes | Linux Debian/Ubuntu preparation only. |  |  |  |  |  |  |  |  |
| starts |  | Pot desktop | . | pnpm, tauri, dev | project | dichiarato | README_EN.md:450 | pnpm tauri dev | Starts the native desktop debug build and the configured Vite development server. | not measured | yes | yes | 60828 is the default configurable native loopback listener. Vite serves assets on port 1420 in development. | webview | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README_EN.md:438"}]` | yes | 60828 | src-tauri/src/server.rs:12 | pot-native, pot-webview |  |  |
| builds |  | Pot desktop | . | pnpm, tauri, build | project | dichiarato | README_EN.md:455 | pnpm tauri build | Builds the Vite bundle and creates the platform desktop installer. | not measured | yes | yes |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README_EN.md:438"}]` |  |  |  | pot-native, pot-webview |  |  |
| starts | pot-webview |  | . | pnpm, dev | project | dichiarato | src-tauri/tauri.conf.json:3 | pnpm dev | Starts the development asset server for the webview. | not measured |  |  | The native Tauri host supplies screenshot, OCR and operating-system IPC. | webview | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README_EN.md:438"}]` |  | 1420 | vite.config.js:14 |  |  |  |
| builds | pot-webview |  | . | pnpm, build | project | dichiarato | src-tauri/tauri.conf.json:4 | pnpm build | Compiles the production webview assets in dist. | not measured |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README_EN.md:438"}]` |  |  |  |  |  |  |
| builds |  |  | . | pnpm, tauri, build, -b, nsis,updater, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/package.yml:214 | pnpm tauri build -b nsis,updater --target | Packages Windows NSIS and updater artifacts for the configured CI architecture. | not measured |  | yes |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/package.yml:207"}]` |  |  |  | pot-native, pot-webview | `{"env": [{"name": "TAURI_PRIVATE_KEY"}, {"name": "TAURI_KEY_PASSWORD"}]}` |  |
| debug |  | Pot desktop | . | pnpm, tauri, dev | project | dichiarato | README_EN.md:450 | pnpm tauri dev | Runs the desktop development mode. The native host registers a webview devtools command. | not measured | yes | yes |  | webview | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README_EN.md:438"}]` | yes |  |  |  |  | src/App.jsx:49, src-tauri/src/cmd.rs:219 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | units | secret | required | read_in | default_in | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TAURI_PRIVATE_KEY | Signing key supplied to the Windows updater packaging step. | pot-native | yes | yes | .github/workflows/package.yml:212 |  | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/package.yml:212"}]` |
| TAURI_KEY_PASSWORD | Password for the configured updater signing key. | pot-native | yes | yes | .github/workflows/package.yml:213 |  | builds, release | `[{"where": "ci", "how": "secret", "at": ".github/workflows/package.yml:213"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Native desktop prerequisites | The Vite frontend is loaded by a Tauri webview. OCR availability, selection capture and system shortcut behavior depend on the platform. |

### Of the graph

| what | why |
| --- | --- |
| Native desktop prerequisites | The Vite frontend is loaded by a Tauri webview. OCR availability, selection capture and system shortcut behavior depend on the platform. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | External service configuration | Enabled translation and OCR providers are chosen and configured inside the desktop app. | outside_repository |
|  | Additional release build variants | The Windows updater command is representative. The workflow also declares signed macOS builds at .github/workflows/package.yml:130, an additional Windows variant at line 282, and uses the Linux Docker action at line 332. | other_kind |
| pot-webview | The front end has no tests. | package.json declares no test script and the project holds no test file. | no_tests |
| pot-native | The Tauri crate has no tests. | No file under src-tauri/src holds a test function. | no_tests |
