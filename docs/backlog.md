# Daodan: backlog differito, approcci ritirati e storico

**Documento non normativo.** Nulla in questo file può essere citato come requisito dalle [specifiche](specs/README.md), dall'orchestratore, dai contratti degli step o dalla UI. Ogni voce differita rientra nella [roadmap](roadmap.md) solo quando un caso concreto e misurato ne giustifica la riapertura.

---

## Differito (fuori dal perimetro attivo T0–T3)

### 1. Infrastruttura estesa e modello locale per comandi (parti delle ex ondate 6 e 7)
- **Kiri di Daodan su ogni sistema operativo** (fase B1 in codice su Linux come root: `daodan/core/kiri_linux.py`, provato in due corse VM Modal di `RealEngineSmokeTest` + test di namespace generalizzato, e `tests/modal_engine_pytest.py` passato a Kiri) e immagine unica glibc con strumenti scaricati al primo uso; verifica cgroup v1 e passi accanto ai servizi su Kiri; servizi dichiarati altrove (include GitLab, Compose da Makefile). Restano aperti: host Linux con AppArmor attivo o SELinux enforcing; Linux senza root (`container.NO_KIRI_LINUX_USER`, B4); macOS su un Mac vero (`container.NO_KIRI_HERE`, B5); i controlli di salute dei servizi, il seccomp predefinito e i nomi brevi delle immagini su Kiri (B2); gli altri launcher dei benchmark su Modal ancora su Docker, `project-model` e `frontiers` (B3; `blind-discovery` è passato a Kiri). Il Docker o il Podman dell'utente non si usano mai.
- **Kiri 0.3.2 su Windows (verifica host):** il 9 dicembre 2026 Daodan è passato da Kiri 0.3.0 (ritirato da runkiri.com) a 0.3.2 (`daodan/core/container.py`, sha256 da `SHA256SUMS` della release v0.3.2) con `RealEngineSmokeTest` verde su Modal Linux VM (`ap-g0eiOvhLhOaK7pJ33UrfYg`). **Chiuso** il 26 dicembre 2026: la stessa suite è verde sulla distribuzione WSL 2 di un Windows vero ([corsa](https://github.com/acaprino/daodan/actions/runs/51943980665)).
- **Modello piccolo locale per scegliere i comandi** (candidati: Gemma 3 / FunctionGemma, solo selezione di comandi già nei file, grado `proposto`): richiede prima il benchmark a 4 bracci sul corpus. Fase B, con una spec sua (proprietario, 26 novembre 2026). Il contratto è nel codice dal 4 dicembre 2026 (black box `commands`, [`daodan/core/delegated_tasks`](../daodan/core/delegated_tasks/README.md)), con le etichette del corpus nel suo schema; restano il modello e il benchmark.
- **Riproduzione finding e indagine nel container** (dopo fix `review-quality-gates`).
- **Anagrafica globale delle versioni degli strumenti esterni** (nome, versione, origine, sha256 al posto delle ~60 costanti negli adattatori). Riguarda i binari distribuiti con Daodan. Il [registro di compatibilità](upstream-gaps.md#version-support) raccoglie le prove per operazione e versione del progetto.
- **Contratti aggiuntivi:** forma della risposta contro ciò che il client legge; contratti fra repository; coda di domande imposta dalla macchina, fusione varianti e flussi di interfaccia (ex ondata 8, voci 6, 9, 12).

### 2. Ricerca, embedding e review (ex ondata 9)
- Anagrafica dei flussi e legami `avvia`, `condivide`, `stesso dato` calcolati dalla mappa.
- Embedding su anagrafica e nodi (EmbeddingGemma 2 non misurato; scelta aperta su chi scarica i pesi).
- Pacchetto di review dalla ricerca: **onere della prova aperto** — la fase 3 ha già misurato che i flussi non aiutano la review; va esplicitata l'ipotesi nuova e misurata prima di adottarlo.
- **Copertura dell'intero sorgente — Parte B (riuso celle) e prova preparazione 3 richieste:** non implementate / non eseguite *(accertato nel codice: la Parte A è già implementata in `daodan/core/composition.py` e misurata in `benchmarks/whole-source-coverage/README.md`)*.
- **Run di lavoro e regole 1–4 della review:** già implementati nel codice *(accertato in T0 punto 4)*; restano in backlog solo le eventuali prove con modello delle regole 1 e 4.
- Phase 0 «dalla richiesta ai file» (scritta, mai eseguita in review completa), micro skill e baseline per stack (confronto a 4 bracci mai fatto).
- Revisori per framework: soppressione senza import per `react` e `tauri`, 3 segni al registro `[deciso]`.
- **[difetto]** `graph` (`ValueError`) e `edit_impact` (`missing_store`).

- **Accessi e credenziali per ogni adattatore** (chiesto dal proprietario, 29 novembre 2026): prima la via del progetto (la sessione raccolta dai test Playwright, l'ambiente della CI), poi le lacune precise (`login_not_passed`, `secret_not_given`, `login_not_tested`), infine la persona per ciò che il progetto non dà. L'ultima parte è fatta per le variabili di un avvio e per i login web ([decisione](adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)). Il resto è proposto in [`docs/specs/proposed/access-and-credentials.md`](specs/proposed/access-and-credentials.md); nel piano c'è solo il riconoscimento web (`T3.B.38`).
- **Indirizzi e connessioni nel grafo e nei flussi** (14 dicembre 2026): l'[ADR](adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md) è proposto e il [piano](plans/indirizzi-e-connessioni.md) non è iniziato. Prima le misure di I0: il giudizio del modello, le righe di binding e gli agganci del runtime dietro il proxy.
- **[ZAP come proxy passivo in Kiri](specs/proposed/zap-passive-scan.md)**. Le [prove isolate](../benchmarks/zap-proxy/README.md#browser-and-restart-results) coprono service worker, porte, tunnel e recupero della VM. Con richiesta passiva il motore evita di ripetere l'esecuzione e [limita le copie ai file previsti](../benchmarks/zap-proxy/README.md#kiri-output-isolation-before-measurement). Il log dell'app resta nella VM, le query inviate dal browser escono come `?[query]`, i file del driver malformati valgono come assenti e i puntatori delle evidenze salvate si ricontrollano alla riapertura. Il [piano](plans/zap-passive-scan.md) mantiene il proxy disabilitato. Ogni visita conta i suoi scambi per fonte e la review consegna l'avviso solo al revisore del gestore. Il browser passa da ZAP in una fase propria per ogni app web, immagine o processo, e le HMAC del lettore sono uguali a quelle del browser nell'[accettazione Z2](../benchmarks/zap-proxy/README.md#process-apps-behind-zap-pairs-canary-and-faults-before-measurement) in Kiri. Restano aperti la scelta nell'App e in MCP, autorizzazioni dei servizi, percorsi e testo libero nei rapporti e il confronto sul campione di Z0.
- **Otto ruoli di sicurezza dalle classi di `cloudflare/security-audit-skill`** (28 novembre 2026): sono nel catalogo, fuori da `security-auditor`, richiesti da un percorso di confine o scelti dalla Phase 1 dai mandati ([ADR](adr/2026-12-19-bring-security-classes-in-by-mechanism.md)). **Onere della prova aperto:** nessun benchmark con semi ed esche li misura, e i revisori aggiunti senza un valore misurato sono già stati ritirati una volta (tabella «Fermo o ritirato», revisori per framework). Origine, proprietari e scelte aperte in [`docs/research/review-security-classes.md`](research/review-security-classes.md). **19 dicembre 2026:** stessa condizione per le tre lenti (`control-parity`, `secure-default`, `value-abuse`), i due ruoli (`agent-harness`, `execution-containment`), le classi di `trust-boundaries.md` e la voce sui fratelli di un finding nel critico: la prima misura da fare è se una lente trova ciò che i ruoli di dominio perdono senza ripeterli.
- **Viste che l'incarico di accessibilità non riconosce** (22 dicembre 2026): React in `.js`, ERB, Razor, Twig, Astro, Sass indentato e `.pcss`, quando nessuna riga cambiata nomina un controllo. Aggiungere le desinenze cambia tutto l'incarico, non solo `ui-layering-auditor`: prima servono la regola di decisione e una misura su più progetti del corpus.

### 3. App standalone, UI completa ed esploratore (ex ondata 10)
- **Collegare un file `.daodan` ai sorgenti (riga 57).** Usare `source_snapshots.repository_uri` per proporre una cartella locale, un percorso relativo, una condivisione di rete o un repository Git (GitHub, GitLab e altri). Prima di accedere alla destinazione chiedere il consenso della persona. Definire la base dei percorsi relativi anche per i file caricati dal browser. Verificare che i sorgenti corrispondano alla versione analizzata prima di consentire l’esecuzione nel container. La conferma dei comandi resta indipendente.
- Server applicativo, coordinatore della coda, adattatori motori con prova di capacità, annullamento e ripresa.
- **Motori AI via Vago + Mukade CLI (deciso il 9 dicembre 2026):** decisione in [Call every model through Mukade CLI and discover harnesses with Vago CLI](adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md). Sostituire `ClaudeCode`/`Codex`/`OpenAICompatible` in `daodan/core/engines.py` con **Vago CLI** (`vago list --json`) per elencare le harness locali e **Mukade CLI** (`mukade models --json`, `mukade ask --json`) per modelli ed esecuzione verso harness locali e servizi API OpenAI-like (con `--mcp` isolato e `--schema`). Risposta a fine turno in v1; nella release desktop solo binari CLI (`tools/vago.exe`, `tools/mukade.exe`, nessuna UI) dalle release GitHub di produzione.
- **Streaming live delle risposte AI in UI (oltre v1, 9 dicembre 2026):** aggiungere `--stream` (NDJSON) a `mukade ask` e una card o pannello sidebar nell'App per mostrare testo e chiamate tool in tempo reale.
- Accesso GitHub: GitHub App, device flow, token nel portachiavi.
- Servizio locale portabile HTTP con token; verifica licenza Kiri per ridistribuzione e portachiavi Linux headless.
- Salvataggio del percorso e stato della scheda; pannelli ridimensionabili e tastiera dell'esploratore. La mappa a livelli sullo schermo è nel piano (`T2.D`).
- Riduzione di `docs/pipeline/` da due viste («Oggi nel codice» e «Piano») a una sola.

### 4. Superfici differite (ex ondata 11)
*Decise come parte della visione il 25 novembre; finché non implementate emettono `ui_execution_deferred:<superficie>`.*

Il passo 7 distingue una piattaforma differita (`ui_execution_deferred:<surface>`) da una finestra aperta senza
controlli utilizzabili (`window_not_explored`). Gli scenari Android e Windows qui sotto sono ipotesi. La scelta di
un ambiente isolato per gli eseguibili Windows resta [aperta](plans/esplorazione-ui-guidata-dall-ai.md#decisioni-per-alfio).
Regole comuni: nulla dell'host; tutto è scaricato nel magazzino di Daodan ed eseguito nel container dietro il
firewall, dopo un consenso esplicito per peso, licenze e spazio disco; dove manca ciò che serve (`/dev/kvm`, il
consenso) resta la lacuna dichiarata, con la causa.

- **Desktop Linux** (`surface: "desktop"`): non è più differito. Daodan avvia la finestra su uno schermo privato in
  Kiri. Il lettore Tk usa le API del toolkit. AT-SPI può leggere i controlli pubblicati da GTK e Qt. Il giro
  ordinario usa la prima lettura e, con il recorder Python, misura le pressioni richieste. La rilettura dopo ogni
  gesto e il clic guidato da un'immagine sono stati provati su
  [finestre sintetiche](../benchmarks/ui-vision/agent.md#live-results). Una finestra i cui controlli nessun
  lettore riesce a usare resta `window_not_explored`: vedi i
  [lettori desktop](architecture/services/desktop-windows.md#readers).
- **Avvii Linux che si fermano** nella [misura sui progetti veri](../benchmarks/window-starts/README.md#real-projects-from-the-source-to-the-window),
  con una causa che vale per altri progetti. Ognuno chiede prima una regola di decisione e una misura:
  - l'ordine di compilazione scritto solo nella soluzione .NET (DevToys): si potrebbe compilare la soluzione e non il progetto;
  - PowerShell nel container per le build .NET che lo chiamano (ILSpy);
  - una build che supera i 15 minuti (Halloy e Krokiet, su una macchina con 4 CPU): il limite è `BUILD` in
    `daodan/core/dynamic/runner.py`, e da misurare è quanto serve davvero a un programma grande;
  - la domanda a Cargo sulle librerie, che su Lapce costa 3 minuti e 38 secondi con due CPU, oltre i tre minuti che si era
    data: compila in una cartella a parte ciò che la build ricompila subito dopo. Da provare è la cartella `target` del
    programma, che accorcerebbe anche la build;
  - un `cargo run` che ricompila dopo la build, dentro i 90 secondi dell'attesa di una finestra (Lapce ne usa 68): uno
    script di compilazione che guarda `.git/HEAD` riparte sempre, perché la copia di Daodan non ha `.git`;
  - un sistema più recente di Ubuntu 24.04 per chi chiede GTK 4.17 (Dialect): lo decide il proprietario.
- **Librerie di sistema di un programma Tauri**: Daodan le chiede a Cargo prima della build
  [solo per una finestra nativa](adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md).
  Le build Tauri sono tra quelle che si fermano per più librerie
  ([misura](../benchmarks/module-runtime/README.md)).
- **GUI Python** (Tkinter, PyQt, PySide, Kivy, Flet): osservazione dinamica con un caso reale per toolkit.
- **Android** (`surface: "android"`: Android SDK, React Native, Expo, Flutter, MAUI):
  - Priorità ai target `web` o `desktop` Linux quando il modulo multipiattaforma (Flutter, Expo, Compose) li
    dichiara già, a costo zero emulatori.
  - Per i moduli solo Android: su approvazione esplicita dell'utente (termini dell'Android SDK e circa 4 GB di
    download), riuso di `cmdline-tools` e `sdkmanager` per scaricare `emulator` e una system image senza finestra
    (`-no-window -no-audio`) dentro il container di Daodan; poi `assembleDebug` -> `aapt2 dump badging` ->
    `adb install`/`am start` -> UI Automator (valutare Appium/Maestro) -> `am profile` (strumento per RN/Flutter
    da scegliere). Richiede `/dev/kvm` esposto dal motore (Linux nativo o WSL 2 con virtualizzazione annidata
    attiva); dove manca resta la lacuna `kvm_unavailable`.
- **Windows nativo** (`surface: "windows"`: WinForms, WPF, WinUI 3, UWP). Il proprietario ha scelto di finire prima Linux
  (27 dicembre 2026). Per ora Daodan nomina il programma .NET solo per Windows che sceglie in una cartella e dice perché non lo avvia
  ([regola](reference/build-tools/dotnet.md#programs-with-a-window)). I due gradini qui sotto restano ipotesi:
  - **Gradino leggero** (Wine + `Xvfb`, circa 500 MB, nessun KVM, su consenso): WinForms e WPF compatibili con
    il registratore .NET di Daodan; la misura dice quali partono e quali no.
  - **Gradino completo** per WinUI 3 (Windows App SDK), UWP e il WPF che Wine non regge: nessun compatibility
    layer su Linux (Wine 10, Proton) implementa `DirectComposition`/DWM completi e l'`AppContainer` WinRT, quindi
    l'esecuzione userebbe una VM Windows 11 di valutazione in container tramite QEMU/KVM (`dockur/windows`, MIT,
    che non ridistribuisce Windows e scarica la ISO di valutazione ufficiale dopo il consenso). Richiede
    `/dev/kvm`, circa 4 GB di RAM e 25–32 GB di disco; senza `/dev/kvm` o senza consenso resta la lacuna
    dichiarata (`kvm_unavailable` / `approval_required`). La misura dice tempi e peso; se entrare nel prodotto lo
    decide il proprietario dopo la misura.
- **[misura]** Disponibilità `/dev/kvm` su Linux nativo, WSL 2 nested, runner Ubuntu di GitHub.
- **macOS e iOS:** fuori perimetro (nessun simulatore in container Linux; vincolo licenza Apple). Il
  [catalogo](reference/stack-catalog.md#interfaces) può indicare iOS come destinazione di una tecnologia anche
  in assenza di un simulatore.

### 5. Scelte aperte non bloccanti
- Chi prepara il modello degli embedding (ex scelta 10).
- Ordine sorgenti (lista scritta vs bisogno dichiarato), `pass` vs `run`, colonna `producer` (ex ondata 4, voce 9).
- Limite di tempo per stage e cursore in byte sul giornale (ex ondata 4, voci 5 e 6).
- Renovate come terzo lettore pacchetti (ex ondata 2, voce 10); corsa settimanale confronto Linguist (ex ondata 1, voce 5).

### 5b. Ingressi dai manifesti di rilascio (deciso dal proprietario il 28 novembre 2026)

- Deployment, StatefulSet e Job di Kubernetes, profili di Skaffold, trigger di Cloud Build in Terraform (5 dei 7 flussi persi su Bank of Anthos, `benchmarks/system-map/README.md`, «Da dove verrebbero gli ingressi persi»). Strumenti ufficiali: `kustomize build`, `skaffold render`/`diagnose`, il lettore HCL di HashiCorp. Si riprende solo se una misura sul corpus mostra che contano su più progetti. I profili (Kubernetes, Skaffold, Compose) sono ripresi nella tranche `T2.F` del piano (decisione del proprietario, 28 novembre 2026); qui restano i trigger di Cloud Build.
- Orari e thread scritti nel codice: nessuna tabella nostra; restano al modello come candidati `residuo` (provenienza «modello»), con i fatti del compilatore sul candidato quando la build gira.

### 5c. Lacune dei framework sotto la soglia (misurate in `T1.C.14`, 28 novembre 2026)

La [misura del 28 novembre](../benchmarks/project-model/README.md) contava meno di tre progetti per
caso. Per le API e `pages/` considerava le 122 fixture con i file. «Non misurate» indica le clonate
che dichiarano il framework. Dal 26 dicembre [basta un caso per indagare una regola generale](../AGENTS.md).

- **Next.js, che cosa l'elenco delle pagine non dice.** Le pagine dei due router si trovano dalla 14 alla 16 ([registro](upstream-gaps.md#nextjs)). Restano fuori le rotte dei metadati, i prefissi di `i18n`, `rewrites`, `redirects` e middleware, e i progetti con Yarn Plug'n'Play. Fonte da valutare per le prime: `routes-manifest.json`, che chiede una build riuscita.
- **React Router `createBrowserRouter`** e **`basename`**: 0 e 0; non misurate 7 (5 senza `@react-router/dev`, che hanno già la lacuna `model_partial` di `react_router`). Fonte: per `basename` il modulo `virtual:react-router/server-build`; per le rotte scritte nel codice nessun comando, l'esplorazione.
- **SvelteKit 1**: 0. **SvelteKit `actions`**: 0; non misurata 1 (`sveltekit-realworld`). Nessun file di `svelte-kit sync` nomina le azioni (`benchmarks/sveltekit-routes`): fonte da valutare.
- **Nuxt 2**: 0 (il corpus ha solo Nuxt 4).
- **Angular `@HostListener` e `host`**: 0; non misurate 3. Fonte: `getHostElement` del controllore dei template (`benchmarks/angular-compiler`).
- **Astro, `astro:routes:resolved`**: 1 (`astro-paper`). Fonte: `sync()` dell'API con l'hook (`benchmarks/astro-compiler`).
- **Go senza framework (`net/http`)**: 0; non misurate 11 con l'id `golang`. Fonte: go/types o scip-go sull'ultimo argomento della registrazione.
- **Wrapper HTTP**. La misura contava un progetto per `httpx` (`mix-edge-submodules`) e uno per `axios` (`mix-php-laravel`). `T1.C.15` aveva inserito solo `requests` in `daodan/data/http-clients.json`. Fonti da valutare in un indice registrato come per `requests` sono il simbolo che scip-python scrive per le funzioni di `httpx` e quello di scip-typescript per `AxiosInstance` (`index.d.ts`).
- **Wrapper HTTP, parti aperte**: il wrapper di un wrapper (serve la prova del wrapper che chiama); i client di altri linguaggi; in Python l'URL passato per nome (`requests.request(method="POST", url=url)`: una lacuna, perché `flows._value` legge gli argomenti per posto; scip-python nomina già il parametro di ogni parola chiave, `request().(url)`), una funzione decorata (una lacuna: il decoratore decide che cosa passa la chiamata) e i metodi di `requests.Session` (non misurati).

### 5d. Collegamenti CSS sotto soglia (`T2.B.17`)

- bulma 7/11 e styled-components-website 12/15 (`benchmarks/inference-audit/README.md`, «Soglia ≥15/15 a mano»): `.button` che non raggiunge il suo CSS Module, `.fas` e `.algolia-content`, `#js-menu-toggle`, lo `<style>` dentro JSX, due variabili CSS di `GlobalStyles.tsx`. Casi di due progetti: si riprendono solo se una misura ne mostra di simili su più progetti, o li chiude l'osservazione nel browser.

### 6. Soluzioni provvisorie da sostituire con quella pulita
*Decisione del proprietario (27 novembre 2026): ogni ripiego accettato per andare avanti si sostituisce, appena possibile, con la soluzione pulita qui accanto.*
- **Lettori SQL e PL/SQL a regex** (`daodan/core/languages/sql.py`, `plsql.py`, deroga di `T1.A.6`): pulita = una grammatica tree-sitter PL/SQL completa (package body, trigger, type body), misurata con `benchmarks/sql-grammar`.
- **Regex rimaste su testo con grammatica** in `daodan/core/indexers/clang.py` (si tolgono in `T2.B.13`), `daodan/core/requirements.py` `EDITABLE` e `preparation.py` `VCS_URL` (si tolgono in `T3.A.8a`): pulita = albero tree-sitter o parser ufficiale.
- **Quarantene di `T0`** (`git show d736df8be:docs/verification/2026-11-25-baseline-t0.md`): Go `replace` e Composer `path` di Stack Analyzer (pulita = rilascio `.6` di Stack Analyzer, `T1.B.4`), test Playwright instabile (`T3.B`), smoke test Desktop con WebView2 vivo dopo l'uscita (Cancello `T1`).
- **Testi accorciati prima del controllo dei segreti** (visto il 26 dicembre 2026). Corretti gli script dei punti d'ingresso e la preparazione del loro container. Nei passi 4, 5 e 7 una causa, un nome o la fine di un log si accorcia ancora prima del controllo, e un segreto a cavallo del taglio non lo riconosce più nessuna regola. Pulita = lo script consegna il testo intero, l'host lo passa da `analysis_services.quoted` e poi lo accorcia, come `frameworks.shortened`. Restano:
  - passo 4: `premap/nx_model.mjs`, dove il messaggio di `JSON.parse` cita una decina di caratteri di ciò che Nx ha stampato;
  - passo 5 (`daodan/core/indexers/`): gli errori di `css_stylus.js`, `css_sass.js`, `css_svelte.js` e `css.py`; i nomi che `css_csstree.js`, `css_expressions.js`, `css_vue.js`, `css_astro.js`, `css_typescript.js` e `css.py` prendono dal sorgente; le cause di `clang_run.py`, `clang.py`, `rust.py`, `go.py`, `typescript_unbound.js` e `engine_pass.py`. In più la causa di `clang_run.configure` e `clang.approved` porta intero l'indirizzo che il proxy non apre, anche con utente e password;
  - passo 7 (`daodan/core/dynamic/`): ciò che l'app stampa e gli errori della pagina (`explore.cjs`, `app.cjs`, `app.py`, `runner.py`); i nomi dei controlli e i titoli delle finestre (`window_probe.py`, `window_reader.py`, `window_tk.py`); la fine del log dei test in ogni osservatore; ciò che `start_dialogue.py` e `ui_dialogue.py` mostrano alla persona;
  - verso il modello e un client MCP: `delegated_tasks/module_commands.py`, che maschera dopo il taglio, e `mcp_service.py`;
  - i `tail` e `head` della shell in `preparation/`, `premap/make.py`, `indexers/typescript.py` e `dynamic/`: tolgono righe intere, quindi tagliano solo un segreto di più righe.
- **Preparatori ancora root** (`T3.A`, decisione 2): passati a `65532` con `--cap-drop ALL` dopo la riga `preparer:` di `benchmarks/egress/modal_hardening.py` il seme Node, la pre-mappa, `indexers/go`, `indexers/rust`, `dynamic/go`, `dynamic/rust`, `dynamic/python` senza requisiti VCS. Restano root: `dynamic/python` con requisiti VCS e la pre-mappa con `git` o con `configure-packages` (apt installa nell'immagine, `IMAGE_NEEDS`), dove girano da root anche i ripristini di vcpkg e Conan del progetto, mentre ogni configurazione è già di `65532`; `dynamic/app` con l'esplorazione e `dynamic/javascript` con Playwright (`playwright install --with-deps` usa apt, `keep_root`); i passi della CI (`steps_script`: un job di CI gira da root, `sudo`/apt); `docker_build` (`keep_root`: lo stadio scrive nelle cartelle dell'immagine); non ancora provati, ognuno chiede una [prova vera](development.md#real-proofs) sua (`modal_hardening.py` è solo nella storia, a `3e5513e9`): `indexers/typescript`, `indexers/css`, `indexers/python`, `indexers/jvm`, `indexers/csharp`, `indexers/clang`, `dynamic/dotnet`, `dynamic/clang`, `dynamic/javascript` e `dynamic/app` senza browser. Pulita = ogni preparatorio come `65532`, con apt fuori dalla preparazione (un'immagine con git e le librerie del browser).
- **File generati riconosciuti solo da `.gitattributes`** (`T1.B`, senza go-enry): pulita = un rilevatore ufficiale del codice generato utilizzabile senza compilare (oggi nessuno: binding `enry` senza wheel, gem Linguist con estensioni native).

---

- **Gruppi `(nome)` di SvelteKit nello schema (`T1.C.7`):** `svelte-kit sync` non scrive un manifesto con il percorso senza gruppi, quindi una rotta in un gruppo ha `schema` `None` e la riga di Noir `/cart` resta separata da `/(shop)/cart`. Pulito: il percorso dal materiale ufficiale di SvelteKit (`@sveltejs/kit`, risoluzione delle rotte), non una regola nostra.
- **Righe senza metodo (`T1.C.7`):** React Router, SvelteKit e Nitro `default` danno la lacuna «senza metodo» nei collegamenti, come Django; per `+server` di SvelteKit i metodi vengono dalle esportazioni (`methods` in `entry-queries.json`).

- **Campi Tauri nello snapshot (`T2.C.6`):** `flows.link_facts` legge ancora `tauri_event` e `tauri_command` dello snapshot; pulito: campi generici `event` e `command` scritti da `languages/semantic.py`.

- **Vista dei flussi (`T2.C.9`–`T2.C.11`):** `to_prove` prende archi interni e uscite dai passi di tutti i flussi (un'uscita che nessun flusso raggiunge non si controlla); condizione e profilo non hanno fonte su nessun passo (domanda «`T2.C`, profili e condizioni»); in `hide` una freccia che parte da un nodo nascosto senza un visibile prima si perde; i segni «Da creare» di `architettura.md` per questi tre passi vanno aggiornati.

- **Genere dei simboli C (`T2.B.20`):** scip-clang 0.4.1 scrive `SymbolInformation.kind` 0, quindi un tipo C è un valore dal descrittore di tipo `#` di SCIP più la lingua del file; pulito: il `kind` dell'indicizzatore quando scip-clang lo scrive. Un `typedef` C++ usato in un cast resta chiamabile. Riga nel registro: [`upstream-gaps.md`](upstream-gaps.md).

- **CSS e markup «lessicali» nello snapshot (Cancello T1, 28 novembre 2026):** su Bank of Anthos i file CSS (8) e di markup (9) hanno lo stato `lexical` nello snapshot e il piano dà `read_code:css` e `read_code:markup` `failed` (`engine_pass.unparsed`: nessun file `ast` o `partial`), con il rimedio «install the snapshot's parser packages». Succede in ogni giro di `modal_pipeline.py` dal 16 novembre (`results/pipeline/2026-11-16-*.json`). *(Aggiornamento 30 novembre 2026: `languages/stylesheet.py`, `languages/sfc.py` e `languages/markup.py` sono stati migrati su tree-sitter in `be14938b2` / `9177da1bd`; resta da verificare sul corpus se lo stato del piano su Bank of Anthos si è chiuso.)*

- **Percorso verticale in una colonna (`T1.E`):** provvisorio finché Sigrid non sistema lo `Steps` orizzontale stretto ([acaprino/sigrid#76](https://github.com/acaprino/sigrid/issues/76)); poi l'App torna alla riga orizzontale.

### 7. Review backend engine (29–30 novembre 2026)

*Report completo nella storia di git (`git show 18c13c697:docs/reviews/2026-11-29-backend-engine-review.md`). Già chiusi su `develop` (`e8cf1389e`, `63d7c94f5`, `26b075be2`, `638621236`, `a05bb3678`, `be14938b2`, `9177da1bd`, `f8ae16ff7`, `bb68716f3`, `79da233ab`, `b0fb232d8`, `a1296ec80`, `38e4af656`, `782d6a529`): hardening sicurezza/confini, bug critici SCIP/cache/commenti/$O(k^2)$ C#, pin SHA-256 Node, Kiri 0.3.0 isolated, unificazione `scip_pb2`, import canonici senza `sys.path.insert`, migrazione tree-sitter/AST/`tomllib` di `stylesheet`/`sfc`/`markup`/`cfamily`/`build_units`/`jvm_files`/`npm_tests`/`doc_review`, cache `_manifest_binding`, lookup SQL `project_file`, rimozione `cascade_scan.py` e `daodan/core/tests/test_modules.py`, test AST dei layer.*

Voci residue ancora aperte:
- **Containerizzazione completa di `indexers/python.py` e `indexers/css.py`:** **chiuso** (entrambi dichiarano `NEEDS_CONTAINER = True` e girano interamente in container via `SandboxSession` + `egress.preflight`: `python.py` prepara venv `uv` solo-wheel e `scip-python`/`pyright` dentro il container tramite `python_prep.py`; `css.py` esegue i 7 parser Node pinnati in batch dentro il container tramite `node_runner` + `tailwind_runner`).
- **Codice morto in `daodan/core/entry_points/`:** **chiuso** (9 dicembre 2026): tolti gli otto moduli non collegati (`django_app.py`, `django_routes.py`, `fastapi_app.py`, `fastapi_routes.py`, `flask_app.py`, `flask_routes.py`, `python_script.py`, `express.py`) con i loro test e fixture, dopo la misura di `benchmarks/route-sources/README.md`.
- **Bug minori e concorrenza residui negli analizzatori/recorder:** data race su `outside`/`table` in `daodan/core/dynamic/jvm_record/Recorder.java`; gestione `Failure:` su `step sdk` in `indexers/csharp.py`; offset UTF-16 in `indexers/java.py`; `lineOf` $O(L)$ e `runCatching` silenzioso in `indexers/KotlinAsk.kt`; regex `CGO` multilinea in `indexers/go.py`; `_closes()` su byte grezzi in `code_graph.py`; `go mod download` per singolo `go.mod` in `preparation.py` su workspace Go (`go.work`) con membri locali non pubblicati (`restore_failed`, ex D-273).
- **Riduzione regex residue sotto il tetto 580 e anti-overfitting:** proseguire la sostituzione delle `re.*` su codice/manifest (`indexers/css.py` 58, `build_units.py` 41, `comment_rewriter.py` 39, `review_roster.py` 31, `indexers/clang.py`+`clang_run.py` 18, `premap/renovate.py` 14, `indexers/python.py` 12, `premap/compose.py` e `python_tests.py` 10); eliminare i riferimenti hardcoded a framework nel core (React/SvelteKit in `indexers/typescript.py` e `languages/javascript.py`, Firebase/Protobuf in `indexers/jvm.py`, 13 librerie CSS-in-JS in `css_typescript.js`, residui Tauri oltre `flows.link_facts`).
- **Split incrementale dei god-module >1.000 LOC e duplicazioni interne:** spezzare per responsabilità `container.py`, `indexers/css.py`, `semantic_store.py` (+ fusione con `semantic_index.py`), `snapshot.py`, `flows.py`, `premap/renovate.py`, `app.py` e `mcp_service.py` (estrazione `facades/{analysis,project}`); unificare le 5 copie di `_ThreadLocalErrorHolder`, evitare le esecuzioni ridondanti di `build_units._read_units()` e valutare streaming/paginazione in `visual.py`/`app_view.py` su grafi ≥80k nodi.

### 8. Prove che aspettano la conversione da Modal

Dal 26 dicembre 2026 [Modal non si usa più](../AGENTS.md#prove-vere-su-github-actions-mai-su-modal-la-regola-del-proprietario-2026-12-26). Le prove che seguono giravano solo lì: restano nel repository con i loro risultati, non si lanciano, e si convertono quando serve la misura. I container veri su Windows e la finestra dell'App hanno già il loro workflow ([Real proofs](development.md#real-proofs)).

**Esempio.** `tests/test_codebase_map_preparation.py` prova un vero pnpm solo dove c'è `MODAL_TASK_ID`, la variabile che mette Modal. Oggi pytest salta quel test ovunque, anche in `windows-containers.yml`. Una corsa verde di quella suite non dice nulla su pnpm.

- **I test dietro `MODAL_TASK_ID`** (`git grep MODAL_TASK_ID -- tests`), lanciati da `tests/modal_pytest.py`: gestori di pacchetti, browser, lettori CSS e clang, servizi, catalogo dei segreti. Eseguono codice fuori da Kiri: anche su GitHub Actions chiedono un container, mai il runner nudo. Solo le registrazioni di `tests/test_codebase_map_dynamic.py` usano il motore di Daodan. Con loro i test che cercano i programmi di quell'immagine: `test_codebase_map_components.py`, `test_codebase_map_css_graph.py` e le finestre di `test_codebase_map_dynamic_app.py`.
- **Le suite del motore**, lanciate da `tests/modal_engine_pytest.py`: su Windows partono già, ma [diverse sono rosse](../benchmarks/minimum-product/findings.md#tests-known-to-be-red) perché nessuno risponde alle loro richieste di rete. La conversione risponde «consenti una volta» per la sola analisi, con `egress.analysis(nome, allow_all_hosts=True)` come fa `tests/test_tool_progress.py`. Spegne anche il motore: `RealContainerSmokeTest` lo lascia acceso e la suite dopo lo trova occupato ([corsa](https://github.com/acaprino/daodan/actions/runs/51943984474)).
- **I test con un modello vero**, lanciati da `tests/modal_live_llm.py`: su Linux costruisce `mukade`, che le release pubblicano solo per Windows.
- **Le misure**: `benchmarks/*/modal_*.py` e chi li lancia, come `corpus.py`, `pilot.py` e `toolchain_releases.py` di `benchmarks/module-runtime/`. I comandi per rifarle, nei loro README, si riscrivono con la conversione.
- **I registratori delle risposte degli strumenti**: `tests/fixtures/premap/**/record.py`, i due `tests/fixtures/http-wrapper*/record_index.py` e quello in fondo a `tests/test_codebase_map_preparation.py`. Partono solo in un container, e quello con gli strumenti lo costruiva `tests/modal_pytest.py`. I due `record_index.py` costruiscono il loro; `outputs/record.py --node` usa Kiri.

Da provare prima di convertire: Kiri su un runner Ubuntu (chiede cgroup v2, e il percorso isolato di ZAP funziona solo su Linux) e il gateway Janura da un runner di GitHub.

## Fermo o ritirato: non si rifà

| Che cosa | Perché | Dove (`614c940`) |
| --- | --- | --- |
| I file che la pre-mappa esclude non si leggono (E1) | Toglierebbe 1.496 file veri, verso cui vanno 96 import | Pipeline, 8.3 |
| Radici e alias degli import da `tsc` | Su 25 progetti veri 0 import guadagnati e 110 persi | Pipeline, 8.3 |
| Un lettore dei soli dati di Linguist | 95 header C++ letti come C, da 8 a 48 s su file costruiti male | Linguaggio |
| Sorgente di Spring | Sulle applicazioni vere Noir dà lo stesso | Piano degli ingressi, 14a–14f |
| Sorgenti di Django, FastAPI e Flask (tolte il 9 dicembre 2026) | Rimisurate nelle condizioni del passo dinamico (variabili, servizi, passi della CI): Flask aggiunge 4 rotte su 443 di Noir, FastAPI non carica nessuna applicazione, Django ne carica 1 su 3 e aggiunge 0 | `benchmarks/route-sources/README.md`; il codice è a `c2b1c175` |
| Lettore di Express e Hono dagli alberi (`entry_points/express.py`, tolto il 9 dicembre 2026) | Come complemento di Noir: su Express 1 legame sbagliato nel campione di 20 (un middleware preso per il gestore), su Hono i prefissi di montaggio persi (0 percorsi giusti su 20). Torna in discussione con una misura dove i prefissi che Noir perde impediscono di legare la rotta alla chiamata del client | `benchmarks/route-sources/README.md`; il codice è a `378b25e0` |
| Sorgenti di Laravel e Rails | Daodan non legge PHP né Ruby | Piano degli ingressi, 14d e 14e |
| `framework.cjs`, lettore di framework scritto a mano | Contro la regola d'oro | Decisione 20 novembre |
| Unità e flussi dentro la review | Su un caso privato nessun difetto in più, dieci run | Flussi nella review |
| Quattro revisori per framework e le undici voci del catalogo | Nessun valore in più sulla baseline | Revisori per framework |
| Il profiler V8 per JavaScript | 47,1%, sotto la soglia: sostituito dal registro esatto | Passo dinamico |
| `plan` come step | Resta una funzione | Pipeline, 8.4 |
| Livelli, collocazione e ridisegno misurati nel browser, come indizio di ogni pressione nel passo 7 (chiuso il 23 dicembre 2026) | Su 18 progetti, 4 esplorati, la misura è esatta e si ripete, ma su `radix-themes` costa il 10,7 % del tempo delle pressioni e il limite, scritto prima, è 10 %. Letti a mano, gli indizi sono veri e quasi sempre dicono un comportamento atteso (un menu, una finestra di dialogo). Il revisore `ui-layering-auditor` continua a leggere il sorgente. Torna in discussione solo con una misura che guarda meno controlli, provata su altri progetti | `benchmarks/ui-flows-auth/layout.md`; il codice della prova è lì accanto |

---

## Domande del piano di refactoring rimaste senza una decisione del proprietario

Scritte fra il 27 e il 28 novembre 2026 in `docs/plans/refactoring.md`, tolto dal repository (vedi lo storico qui
sotto). Le sigle `T…` sono i passi di quel piano. Non sono state riverificate sul codice di oggi: prima di
riaprirne una, controlla che il comportamento descritto sia ancora quello.

- **`T2.D.3`, rotte e schermate:** [deciso, su delega] i simboli di rotte e schermate perdono il tipo (e l'icona) che oggi ricevono dai flussi: il tipo resta solo a chi ha una voce di catalogo, e il ruolo lo dice il flusso. Va bene?
- **`T1.E`, gli ingressi come risultato del loro passo:** le azioni del piano non dicono quante righe hanno scritto (solo `recognize` porta il numero delle tecnologie): `find_entry_points` mostra le sue sorgenti e le righe stanno nei «Percorsi» di `assemble_graph`, che chiedono i legami. Proposta: le azioni `model` ed `entries` portano il numero di ciò che hanno scritto (unità, righe) nel `target`, come `recognize`. Va bene?
- **`T1.E`, testi del server sullo schermo:** cause, rimedi e dettagli delle lacune arrivano in inglese e a volte nominano «pre-map». Proposta: si mostrano come dati, senza tradurli; le parole interne escono solo da quelle dell'app. Va bene?
- **`T1.E`, consensi prima della selezione:** il piano chiede un manifesto, quindi la politica (rete, container) si vede solo a contesto scelto, quando l'analisi è già partita con `list_files` e `read_code`, che non eseguono nulla. Proposta: va bene così; mostrarla prima chiede un piano senza run nel server. Va bene?
- **`T3.B.28`, un comando qualsiasi della CI:** nessun lettore della CI dà una voce `tests` con un runner che nessun osservatore dichiara (`renovate._declared` prende un passo solo se avvia un runner noto), quindi per la CI `T3.B.28` non cambia nulla. Riconoscere «il passo dei test» fra gli script di un workflow sarebbe indovinare: si lascia così (la persona dà il comando nell'App), o c'è un segno ufficiale da leggere? Aperta.
- **`T3.B.28`, il posto di un comando qualsiasi:** [deciso, su delega] tiene il suo runner, quindi con `preselected` lo script e la convenzione della stessa cartella girano entrambi. L'alternativa (lo script al posto della convenzione) toglie corse ma presume che lo script lanci gli stessi test.
- **`T3.B.8`, comandi nell'App:** (1) «Togli il comando» non ha Undo: una proposta tolta non torna `proposto`; serve una conferma prima di togliere? (2) «Imposta il comando» sopra una proposta la fa diventare della persona senza `proposed_by`: va bene, o deve passare da «Conferma»?

## Storico documenti rimossi

Le 19 spec e i 13 piani precedenti sono stati rimossi dal repository il 25 novembre 2026 e restano consultabili nella storia di git al commit `614c940` (`git show 614c940:docs/specs/<nome>.md`). Anche la spec monolitica `docs/specs/2026-11-25-refactoring-completo.md` da cui derivano i tre file attuali resta nella storia di git.

Il piano di refactoring a tranche (`docs/plans/refactoring.md`: T0–T3 verificati, 18 tranche su 19) e la fotografia `docs/plans/prodotto-minimo/stato-2026-12-20.md` sono stati rimossi il 25 dicembre 2026 e restano nella storia di git al commit `d83d58e78` (`git show d83d58e78:docs/plans/refactoring.md`). Della tranche rimasta, `T4.A`, il desktop Linux è in uso e Android e Windows stanno in «Superfici differite» qui sopra. Con lo stesso commit si rilegge la «Sequenza per le interfacce e l'avvio dei programmi» del 19 novembre 2026, tolta da `docs/roadmap.md`: le fasi 1 e 2 sono in uso e descritte nel [passo 4](architecture/steps/04-find-modules.md) e nel [passo 7](architecture/steps/07-run-and-observe.md), la fase 3 è in «Superfici differite».
