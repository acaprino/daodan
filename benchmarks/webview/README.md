# I piloti delle webview

Un'app desktop con una webview si avvia e si pilota nel container di Daodan, senza schermo? Electron con Playwright, Tauri 2 con
`tauri-driver`, Wails con `WebKitWebDriver`. Passo `T3.B.15` di `docs/plans/refactoring.md`; ne dipende `T3.B.16`.

## Parametri

| Parametro | Valore |
|---|---|
| Motore | Docker 29.10.0 in una VM Sandbox di Modal (8 CPU, 16 GiB), una per braccio, come `benchmarks/project-model/modal_engine.py` |
| Immagine | `buildpack-deps:noble` al digest di Daodan (`indexers.typescript.IMAGE`), i pacchetti da apt dalle sue sorgenti |
| Preparazione | `arm.sh <braccio> prepare`, con la rete: pacchetti, toolchain e build del progetto; poi il container diventa un'immagine |
| Pilota | `arm.sh <braccio> drive <variante>` in un container nuovo di quell'immagine, `--network none`, 4 GiB (`dynamic.app.MEMORY`), con `Xvfb` 1280x800 |
| Controlli | letti da `explore.controlsOf`, come l'esplorazione; per WebDriver dal ruolo e dal nome calcolati (`getAriaRole`, `getAccessibleName`) |
| Prova | il campo riceve `test`, il bottone è premuto, la funzione dell'app risponde nella pagina |
| Electron | `electron` 45.3.2, `_electron.launch` di `playwright-core` 1.64.1 (`app.PLAYWRIGHT`), fixture `fixtures/electron-greet` |
| Tauri | `tauri` 2.13.0, `tauri-driver` 2.1.0 con `webkit2gtk-driver`, `selenium-webdriver` 4.52.0, fixture `benchmarks/project-model/fixtures/sys-rust-tauri` |
| Wails | v2.17.1, `WebKitWebDriver`, e `wails dev` aperto nel Chromium di Daodan, fixture `fixtures/wails-greet` |
| Varianti | `plain`; `env`, con le variabili di WebKitGTK per un container (`WEBKIT_DISABLE_DMABUF_RENDERER`, `..._COMPOSITING_MODE`, `..._SANDBOX_THIS_IS_DANGEROUS`); `noname` (Wails), il nome del browser vuoto; `dev-...` (Wails), il server di sviluppo |
| Comando | `modal run benchmarks/webview/modal_webview.py --arms electron,tauri,wails`; risultato in `results/<braccio>.json` |

La fixture `sys-rust-tauri` non ha `icons/icon.png`, che `tauri-codegen` legge su Linux: senza, `cargo build` fallisce
(«failed to open icon»); il banco ne scrive una e ricompila (`tauri.icon_missing`).

## Risultati misurati

29 novembre 2026. Electron e Tauri sulla corsa `ap-Y2GX5jWIyQKUku8densTtg`, Wails su `ap-ngJP4eiyVO4dmSRdcVx4X0` (la sola
differenza è `noname`, che nella prima corsa Selenium rifiutava senza una stringa).

| Braccio e variante | Parte (s) | Controlli letti | Clic, la funzione risponde | Secondi | Memoria RSS, cgroup (MiB, MB) |
|---|---|---|---|---|---|
| Electron `plain` | 0,2 | campo, bottone | sì, dal processo principale (1 chiamata); con CDP il gestore e `preload.js:greet` | 0,4 | 735, 236 |
| Tauri `plain` | 0,2 | campo, bottone | sì, da Rust | 0,8 | 695, 290 |
| Tauri `env` | 0,6 | campo, bottone | sì, da Rust | 0,8 | 455, 193 |
| Wails `plain` | no | no | no: «Failed to match capabilities» | 0,5 | 222, 174 |
| Wails `noname` | no | no | no: nessuna sessione in 300 secondi | 300 | 617, 215 |
| Wails `env` | no | no | no: «Failed to match capabilities» | 0,5 | 220, 156 |
| Wails `dev-plain` | 14,2 | campo, bottone | sì, da Go; con CDP `main.js` e il ponte `ipc.js` | 14,5 | 1046, 1154 |
| Wails `dev-env` | 14,0 | campo, bottone | sì, da Go | 14,3 | 992, 1142 |

La memoria RSS è la somma dei processi (le pagine condivise contano più volte), un limite superiore; quella del cgroup è il picco
del container.

| Preparazione | Electron | Tauri | Wails |
|---|---|---|---|
| Secondi | 15 | 68 | 47 |
| Pacchetti apt, scaricati e su disco | 94 MB, 382 MB (librerie di Chromium, GTK, Xvfb) | 115 MB, 521 MB (WebKitGTK di sviluppo, driver, Xvfb) | 115 MB, 519 MB; col Chromium di `dev` 150 MB, 620 MB |
| Toolchain scaricata | Node 58 MB | Rust 127 MB, Node 58 MB | Go 71 MB, Node 58 MB |
| Librerie del pilota | 14 MB | 39 MB e `tauri-driver` (crate 7 MB, 5 s) | 39 MB |
| Progetto | Electron 124 MB in cache, `node_modules` 301 MB | crate 32 MB, `target` 3,2 GB, binario 201 MB, build 32 s e 5 s | moduli 105 MB, binario 13 MB, build 13 s |
| Picco di memoria | 1,4 GB | 6,5 GB | 3,5 GB |
| Immagine finale (base 1,1 GB) | 2,9 GB | 8,7 GB | 4,5 GB |

- Wails con `WebKitWebDriver`: con il nome `greet` il driver dice che l'app non lo dichiara; con il nome vuoto il nome combacia e la
  sessione non si apre mai. `WebKitWebDriver` chiede che l'app permetta l'automazione (`webkit_web_context_set_automation_allowed`):
  wry, la webview di Tauri, la chiama (`src/webkitgtk/web_context.rs`), nel codice di `wailsapp/wails` la ricerca di GitHub non la
  trova (ramo predefinito). Resta `wails dev`, il comando del framework: serve la stessa app su una porta (34115), con il ponte verso
  Go, e il Chromium dell'esplorazione la pilota come una pagina web.
- Le variabili `env` non cambiano l'esito: Tauri parte anche senza, con 100 MB in meno nel cgroup quando ci sono.
- Electron e Tauri non chiedono la rete durante il pilota (`--network none`); `wails dev` nemmeno, con `GOPROXY=off`.

## Il pilota di Tauri (`T3.B.16.4`)

29 novembre 2026, braccio `tauri-pilot` (`modal run benchmarks/webview/modal_webview.py --arms tauri-pilot`, `ap-bxFaFtYuHTfSdVN5clx1FH`,
`results/tauri-pilot.json`; i primi due giri `ap-HRoNNfppaEEFifwC5LUZoC` e `ap-H9xVaMOH1U1WH6N5Y69pQS`). La stessa fixture, costruita con
il comando ufficiale `tauri build --debug --no-bundle`, senza rete e con 4 GiB (`dynamic.app.MEMORY`); WebKitGTK 2.52.6.

| | `tauri-driver` (`pilot.cjs`, `inspect.cjs wrap`) | Web Inspector remoto (`inspect.cjs http`) |
|---|---|---|
| Si apre | 0,16 s; quattro insieme 0,8 s, ognuno con un profilo suo | 0,67 s; quattro insieme 0,7 s |
| Controlli | ruolo e nome calcolati, una chiamata per elemento | ruolo e nome calcolati, 0,25-0,5 ms per elemento |
| Pressione | un clic vero (`isTrusted`) | `click()` con il gesto simulato (`emulateUserGesture`), non `isTrusted` |
| Gestore | no | sì: la pausa su `submit`, `main.js` riga 7 |
| Funzioni che girano | no | sì, i blocchi eseguiti di ogni script (`Runtime.getBasicBlocks`) |
| Comando verso Rust | sì, solo con `fetch` sostituita nella pagina: `POST ipc://localhost/greet`, dalla riga `main.js:8` | sì, `Network.requestWillBeSent`: `POST ipc://localhost/greet` |
| Pacchetti in più | `tauri-driver`, `webkit2gtk-driver`, `selenium-webdriver` (25 MB) | nessuno |

- I due non stanno insieme: con `WEBKIT_INSPECTOR_HTTP_SERVER` la sessione di `tauri-driver` non si apre (20 secondi, il profilo non
  conta: `xdg` sì, `inspector` e `xdg-inspector` no). Resource Timing non elenca le richieste `ipc:`.
- Il Web Inspector remoto è di WebKitGTK (dal 2.38, documentato per WPE e GTK); una build di debug di Tauri lo permette. La risposta di Rust
  arriva nella pagina in tutti e due i modi.
- Build in 4 GiB: picco 3,7 GB e 42 secondi come è; 2,6 GB e 36 secondi senza le informazioni di debug (`CARGO_PROFILE_DEV_DEBUG=0`).
  Dopo `--`, la CLI passa a cargo `--message-format=json`, che dice l'eseguibile (`executable`).
- **Braccio `tauri-react`** (`modal run benchmarks/webview/modal_webview.py --arms tauri-react`, `ap-VRrPmsVbvYqjCPqSCjquA4`, `results/tauri-react.json`):
  `mix-poly-firebase/react-app` (React + Vite + `tauri-cli` 2.13.0). Build senza info di debug (`build-nodebug`): 41 s, picco cgroup 2,6 GB (`target` 1,35 GB).
  Nella finestra costruita (`http`, 0,67 s) lo script è `tauri://localhost/assets/index-DxBtJG9J.js`, minificato e senza source map (pausa su `z0`, `la`);
  nella finestra di sviluppo (`dev`, `npm run tauri -- dev --no-watch`, pronta in 9,0 s, 22 s totali) Vite serve `http://localhost:5173/src/App.tsx` e `src/checkout.ts`
  con source map inline (`data:application/json;base64,...`) e il controllo `Buy` si preme con le sue funzioni e richieste.
- **Braccio `who`** (`tauri-pilot:who`, `who.cjs`, `ap-lV6Bb4SsrLAWtNRgx782Tk`): sonda proxy che identifica il processo chiamante da `/proc/net/tcp`.
  Durante `tauri dev --no-watch` su Linux la richiesta a `github.com:443` (e al redirect `release-assets.githubusercontent.com:443`) viene da `tauri-bundler`
  dentro la CLI di Tauri: `crates/tauri-cli/src/interface/rust.rs` chiama `gst_plugin::install` (`crates/tauri-bundler/src/bundle/linux/gst_plugin.rs`) per
  scaricare `libgsttauriasset-x86_64.so` (audio/video su `asset://`). Verificati `tauri dev --help` (in `results/tauri-react.json`) e il sorgente della CLI:
  nessuna opzione ufficiale per disabilitarlo (c'è solo `TAURI_BUNDLER_TOOLS_GITHUB_MIRROR` per deviare l'URL). L'app parte anche senza (logga un avviso e prosegue),
  ma nell'App la connessione tenuta dal proxy aspetta la risposta della persona: resta una domanda di rete.

## Esito per `T3.B.16`

- Electron: `_electron.launch` di Playwright, con il lettore dell'esplorazione e la copertura CDP che ha già.
- Tauri 2: finestra di sviluppo (`tauri dev --no-watch`) pilotata dal Web Inspector remoto di WebKitGTK (`WEBKIT_INSPECTOR_HTTP_SERVER`, `webkit.cjs`), che dà controlli, gestore con source map, blocchi eseguiti e richieste `ipc://`; `tauri-driver` non dà né gestore né copertura e non convive con l'inspector.
- Wails v2: `wails dev` aperto come pagina web; l'app impacchettata non è pilotabile ed è una lacuna con questa causa.

## Non misurato

- Wails v3, e Tauri 1.
- Un'app che chiede una GPU, il portachiavi, il vassoio di sistema o D-Bus (il container non ne ha).
- L'archivio Debian invece di Ubuntu: l'immagine di Daodan è `noble`, e `Xvfb` viene dal suo archivio.
- macOS e Windows (fuori perimetro, `T3.B.16`).
