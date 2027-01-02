# Daodan: backlog differito, approcci ritirati e storico

**Documento non normativo.** Per le attività in corso consulta la
[roadmap](roadmap.md), per i requisiti le [specifiche](specs/README.md).
Per riaprire una voce basta un caso misurato da cui ricavare una regola generale.
Le sigle T0–T3 rimandano al [piano di refactoring archiviato](#storico-documenti-rimossi).

## Differito (fuori dal perimetro attivo T0–T3)

### 1. Infrastruttura estesa e modello locale per comandi (parti delle ex ondate 6 e 7)
- **Kiri su altri sistemi.** Dopo la [verifica su WSL 2](https://github.com/acaprino/daodan/actions/runs/51943980665)
  del 26 dicembre 2026 restano Linux senza root, AppArmor o SELinux attivi, cgroup v1 e macOS su un Mac vero.
  Per i servizi restano da valutare i controlli di salute, il profilo seccomp, i nomi brevi delle immagini e le
  dichiarazioni fuori dalla configurazione principale. Valutare anche un’immagine glibc con strumenti al primo uso.
  I vecchi lanciatori di `project-model` e `frontiers` aspettano la [conversione](#8-prove-che-aspettano-la-conversione-da-modal).
  Daodan non usa Docker o Podman dell’utente.
- **Modello piccolo locale per scegliere i comandi** (candidati: Gemma 3 / FunctionGemma, solo selezione di comandi già nei file, grado `proposto`): richiede prima il benchmark a 4 bracci sul corpus. Fase B, con una spec sua (proprietario, 26 novembre 2026). Il contratto è nel codice dal 4 dicembre 2026 (black box `commands`, [`daodan/core/delegated_tasks`](../daodan/core/delegated_tasks/README.md)), con le etichette del corpus nel suo schema; restano il modello e il benchmark.
- **Riproduzione finding e indagine nel container** (dopo fix `review-quality-gates`).
- **Anagrafica globale delle versioni degli strumenti esterni** (nome, versione, origine, sha256 al posto delle ~60 costanti negli adattatori). Riguarda i binari distribuiti con Daodan. Il [registro di compatibilità](upstream-gaps.md#version-support) raccoglie le prove per operazione e versione del progetto.
- **Contratti aggiuntivi:** forma della risposta contro ciò che il client legge; contratti fra repository; coda di domande imposta dalla macchina, fusione varianti e flussi di interfaccia (ex ondata 8, voci 6, 9, 12).

### 2. Ricerca, embedding e review (ex ondata 9)
- Anagrafica dei flussi e legami `avvia`, `condivide`, `stesso dato` calcolati dalla mappa.
- Embedding su anagrafica e nodi (EmbeddingGemma 2 non misurato; scelta aperta su chi scarica i pesi).
- Pacchetto di review dalla ricerca: **onere della prova aperto** — la fase 3 ha già misurato che i flussi non aiutano la review; va esplicitata l'ipotesi nuova e misurata prima di adottarlo.
- **Copertura del sorgente.** Restano da provare il riuso delle celle e la preparazione in tre richieste.
  La [misura della parte A](https://github.com/acaprino/daodan/blob/3e5513e9d43836af1997fa17a81bd8787339b722/benchmarks/whole-source-coverage/README.md)
  riguarda la versione precedente del corpus.
- **Regole 1 e 4 della review.** Restano eventuali prove con il modello.
- Phase 0 «dalla richiesta ai file» (scritta, mai eseguita in review completa), micro skill e baseline per stack (confronto a 4 bracci mai fatto).
- Revisori per framework: soppressione senza import per `react` e `tauri`, 3 segni al registro `[deciso]`.
- **[difetto]** `graph` (`ValueError`) e `edit_impact` (`missing_store`).

- **Accessi e credenziali per ogni adattatore** (chiesto dal proprietario, 29 novembre 2026): prima la via del progetto (la sessione raccolta dai test Playwright, l'ambiente della CI), poi le lacune precise (`login_not_passed`, `secret_not_given`, `login_not_tested`), infine la persona per ciò che il progetto non dà. L'ultima parte è fatta per le variabili di un avvio e per i login web ([decisione](adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)). Il resto è proposto in [`docs/specs/proposed/access-and-credentials.md`](specs/proposed/access-and-credentials.md); nel piano c'è solo il riconoscimento web (`T3.B.38`).
- **Indirizzi e connessioni.** Il [piano](plans/indirizzi-e-connessioni.md) distingue il prerequisito Kiri
  già verificato dalle [misure I0](../benchmarks/service-hosts/README.md). Il lavoro su `hosts` al passo 4
  è in [roadmap](roadmap.md). Resta proposta [l’estensione al grafo e ai flussi](adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md).
- **[Proxy passivo ZAP in Kiri](specs/proposed/zap-passive-scan.md).** Il [piano](plans/zap-passive-scan.md)
  tiene disabilitata l’acquisizione. Dopo le [prove isolate](../benchmarks/zap-proxy/README.md#browser-and-restart-results)
  e l’[accettazione Z2](../benchmarks/zap-proxy/README.md#process-apps-behind-zap-pairs-canary-and-faults-before-measurement)
  restano la scelta in App e MCP, le autorizzazioni dei servizi, la protezione dei percorsi e del testo libero
  nei rapporti e il confronto sul campione Z0.
- **Otto ruoli di sicurezza dalle classi di `cloudflare/security-audit-skill`** (28 novembre 2026): sono nel catalogo, fuori da `security-auditor`, richiesti da un percorso di confine o scelti dalla Phase 1 dai mandati ([ADR](adr/2026-12-19-bring-security-classes-in-by-mechanism.md)). **Onere della prova aperto:** nessun benchmark con semi ed esche li misura, e i revisori aggiunti senza un valore misurato sono già stati ritirati una volta (tabella «Fermo o ritirato», revisori per framework). Origine, proprietari e scelte aperte in [`docs/research/review-security-classes.md`](research/review-security-classes.md). **19 dicembre 2026:** stessa condizione per le tre lenti (`control-parity`, `secure-default`, `value-abuse`), i due ruoli (`agent-harness`, `execution-containment`), le classi di `trust-boundaries.md` e la voce sui fratelli di un finding nel critico: la prima misura da fare è se una lente trova ciò che i ruoli di dominio perdono senza ripeterli.
- **Viste che l'incarico di accessibilità non riconosce** (22 dicembre 2026): React in `.js`, ERB, Razor, Twig, Astro, Sass indentato e `.pcss`, quando nessuna riga cambiata nomina un controllo. Aggiungere le desinenze cambia tutto l'incarico, non solo `ui-layering-auditor`: prima servono la regola di decisione e una misura su più progetti del corpus.

### 3. App standalone, UI completa ed esploratore (ex ondata 10)
- **Collegare un file `.daodan` ai sorgenti (riga 57).** Usare `source_snapshots.repository_uri` per proporre una cartella locale, un percorso relativo, una condivisione di rete o un repository Git (GitHub, GitLab e altri). Prima di accedere alla destinazione chiedere il consenso della persona. Definire la base dei percorsi relativi anche per i file caricati dal browser. Verificare che i sorgenti corrispondano alla versione analizzata prima di consentire l’esecuzione nel container. La conferma dei comandi resta indipendente.
- Server applicativo, coordinatore della coda, adattatori motori con prova di capacità, annullamento e ripresa.
- **Risposte IA in tempo reale.** Valutare lo streaming di `mukade ask` e la visualizzazione di testo
  e chiamate agli strumenti nell’App. Il [contratto in uso](adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
  consegna la risposta alla fine del turno.
- Accesso GitHub: GitHub App, device flow, token nel portachiavi.
- Servizio locale portabile HTTP con token; verifica licenza Kiri per ridistribuzione e portachiavi Linux headless.
- Salvataggio del percorso e stato della scheda; pannelli ridimensionabili e tastiera dell'esploratore. La mappa a livelli sullo schermo è nel piano (`T2.D`).
- Riduzione di `docs/pipeline/` da due viste («Oggi nel codice» e «Piano») a una sola.

### 4. Superfici differite (ex ondata 11)

Il passo 7 distingue una piattaforma differita (`ui_execution_deferred:<surface>`) da una finestra aperta senza
controlli utilizzabili (`window_not_explored`). Gli scenari Android e Windows qui sotto sono ipotesi. La scelta di
un ambiente isolato per gli eseguibili Windows resta [aperta](plans/esplorazione-ui-guidata-dall-ai.md#decisioni-per-alfio).
Regole comuni: nulla dell'host; tutto è scaricato nel magazzino di Daodan ed eseguito nel container dietro il
firewall, dopo un consenso esplicito per peso, licenze e spazio disco; dove manca ciò che serve (`/dev/kvm`, il
consenso) resta la lacuna dichiarata, con la causa.

Il [desktop Linux](architecture/services/desktop-windows.md#readers) è già in uso.
Le [prove su finestre sintetiche](../benchmarks/ui-vision/agent.md#live-results) riguardano anche la
rilettura dopo ogni gesto e il clic guidato da un’immagine.

**Problemi aperti su Linux**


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

**Piattaforme differite**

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
- Limite di tempo per gli stage diversi dal passo 5, che ne ha uno per analizzatore
  ([ADR](adr/2027-01-01-give-each-analyzer-one-time-limit-shared-by-its-units.md)), e cursore in byte sul giornale
  (ex ondata 4, voci 5 e 6).
- Corsa settimanale di confronto con Linguist (ex ondata 1, voce 5).
- **Pacchetti npm nelle unità di altri ecosistemi.** Se il negozio ha `pyproject.toml` e `package.json` nella stessa
  cartella, anche l'unità Python elenca React e i pacchetti del lockfile npm. Lo stesso vale per Ruby, Maven e Cargo: 316
  dipendenze dirette nei cinque progetti della [prova sugli override](../benchmarks/mercury-kiri/README.md#node-overrides),
  e 3.041 righe di lockfile in [29 progetti](plans/unificazione-stack-analyzer.md#esito-della-migrazione). La copia che una
  regola di `overrides` ha scelto arriva già solo alle unità nate da quel `package.json`. Serve una decisione del
  proprietario: la stessa regola per questi pacchetti cambia ogni ecosistema.
- **Arco da Maven a npm.** In `spring-boot-admin` frontend-maven-plugin lancia `npm ci` e mette il frontend nel jar. Daodan
  non scrive l'arco, quindi un avviso su una libreria del frontend non si collega al jar. Il modello Maven legge già i plugin.
  Ne dipende la riga `esbuild` 0.28.2, su cui [due conti delle 82](../benchmarks/mercury-kiri/README.md#node-overrides) non
  sono d'accordo.
- **BuildKit con un `.env` segnalato.** Se il controllo dei segreti trova qualcosa in un `.env` tracciato, Daodan nasconde
  ogni suo valore nella risposta di `daodan-dockerfile`, anche `0`. La cartella `results/0` diventa un percorso non sicuro
  e il progetto perde [tutti i Dockerfile](../benchmarks/mercury-kiri/README.md#the-eleven-pairs-with-a-source-that-did-not-end).
  Succede in quattro progetti. Il proprietario deve decidere quali valori nascondere in quella risposta, che cita file già
  tracciati: la [regola di oggi](architecture/services/secrets-and-masking.md#container-environment-protection-and-output-masking)
  li nasconde tutti.
- **Un sink di Serilog fa comparire un servizio che il progetto non usa.** `graylog` e `azure.applicationinsights` si
  riconoscono dal solo pacchetto NuGet del loro sink. I due progetti del corpus che ne hanno uno non usano il servizio:
  in [`jellyfin`](../examples/jellyfin/expected.json) né il codice né `logging.json` nominano il sink di Graylog, in
  [`ardalis-cleanarchitecture`](../examples/ardalis-cleanarchitecture/expected.json) la configurazione di Application
  Insights è commentata. Il proprietario deve decidere se il solo pacchetto basta: lo dicono le righe 21
  (`azure.applicationinsights`) e 80 (`graylog`) di
  [`service-rule-evidence.tsv`](../tests/fixtures/benchmarks/project-model/service-rule-evidence.tsv). Se non basta, si
  tolgono le due righe con le due regole, e il servizio aspetta una prova d'uso, come la sezione `Serilog` della
  configurazione.

  **Esempio.** `Shop.csproj` ha `Serilog.Sinks.Graylog` e nessun file lo configura. Daodan scrive lo stesso Graylog tra i
  servizi dichiarati, con la riga del `.csproj` come prova.
- **Alias di TypeScript.** In quattro progetti `typescript` è un alias npm di `@typescript/typescript6`. Il pacchetto è
  nell'inventario, la versione dello strumento no. Nessuna installazione la usa, solo la scheda del modulo. Da decidere se
  un alias dichiara la versione di uno strumento.
- **Cartella privata dopo il ripristino di Node** (fuori da Mercury, uguale con il lettore di prima). In `navidrome` il
  ripristino lascia nella sua home `.config`, che apre solo l'utente 65532. Il passo `own` esegue poi `chown -R` da root con
  la sola capacità `CHOWN`, non può leggerla e l'esecuzione finisce. Succede anche in `bootzooka` e `plausible`
  (`.cache/swc-native-65532`) e in `nx-examples` (`.nx`). I quattro restano senza `tsc` e senza i pacchetti npm installati:
  sono quattro delle [undici coppie con una fonte mancante](../benchmarks/mercury-kiri/README.md#the-eleven-pairs-with-a-source-that-did-not-end).
  Non si corregge ora perché cambia i permessi di un container. Il proprietario sceglie se dare un'altra capacità a quel
  passo o se non eseguirlo dopo `clone-node` (`container.own`, `node_preparation.clone`). Anche `tool_phase` chiude con lo
  stesso `chown`. Pulito quando la [prova in Kiri](../benchmarks/mercury-kiri/native/test_06_copertura.py) trova `tsc` e i
  pacchetti installati nei quattro progetti.
- **La CI prima del file del progetto.** Un file del progetto e un lavoro della CI possono chiedere, per la stessa cartella,
  due versioni diverse di uno strumento. Oggi vince la CI, perché il suo lettore ha un rango più alto: era così già prima
  della `.45`. Nel corpus, il 2 gennaio 2027, cambia la scelta in due progetti: `heroui` prende Node 24 e non il 22.22.2 di
  `.nvmrc`, `primer-react` prende 24 da tre workflow generati e non 26.4.0. In entrambi 24 rispetta `engines`. Non si
  corregge ora perché cambia la versione con cui si prepara un progetto. Pulito quando `preparation._requests` e
  `module_derive.attach_toolchains` mettono le righe della CI dopo i file della stessa cartella, e una prova in Kiri prepara
  i due progetti con la versione di `.nvmrc`.

  **Esempio.** Il negozio ha 22 in `.nvmrc` e un lavoro su Ubuntu con Node 20. Daodan mostra e installa 20, e una lacuna
  nomina il 22.
- **Il contenitore di sviluppo nel suo posto normale.** Con il file in `.devcontainer/devcontainer.json` il modulo mostra la
  versione del contenitore, ma quasi tutte le installazioni usano quella che Daodan sceglie da solo
  ([quali, con un esempio](reference/tool-playbook.md#ci-evaluation--apt-prerequisites)). Era così già prima della `.45`. Non
  si corregge ora perché da sola la correzione peggiora due progetti del corpus: in `hoppscotch` il contenitore dice Node
  18 e due pacchetti chiedono `>=22`, in `streamlit-llm-examples` dice Python 3.11, con cui Daodan non può registrare i
  test. Pulito quando `stated_for` parla della cartella che contiene `.devcontainer`, la scelta di Node rispetta anche gli
  `engines` dei pacchetti sotto, e una prova in Kiri prepara `hoppscotch`.
- **Due perimetri per la documentazione.** Il passo 1 etichetta come documentazione `docs/`, `examples/` e `samples/` in
  cima al progetto. Mercury e il controllo delle dipendenze saltano quei file, i lettori del passo 4 li leggono. Per
  `wallabag`, che è PHP, la preparazione chiede così Go 1.22.5 (`doc/go.mod`), per `gh-dash` Node 20 e pnpm 10.14.0
  (`docs/`). La differenza è più vecchia di Mercury. Nel corpus, il 2 gennaio 2027, 538 pacchetti di 61 file li dava solo
  il passo 4: prima di toglierli si decide se un esempio che si può avviare fa parte del progetto. Pulito quando i passi 3,
  4 e 9 applicano la stessa regola, anche alle versioni degli strumenti, e il confronto sul corpus spiega ogni riga
  cambiata. Le cartelle nascoste non c'entrano: quelle che nessun criterio nomina
  [restano fuori per tutti](architecture/steps/01-list-files.md), tranne le liste di pip tracciate da Git.
- **Due produttori per le dichiarazioni.** Un `package.json` lo leggono sia Mercury sia il passo 4. Le righe uguali si
  uniscono e tengono entrambe le fonti, ma due parser possono dire cose diverse dello stesso file. Oggi nessuno dei due
  [contiene tutte le righe dell'altro](plans/unificazione-stack-analyzer.md#esito-della-migrazione): le versioni `catalog:`
  di pnpm, per esempio, le risolve solo il passo 4. Toglierne uno farebbe perdere fatti. Pulito quando ogni formato ha un
  lettore solo, con il parser ufficiale, e il corpus non perde righe. Si procede un formato alla volta, da
  `requirements.txt`, che il passo 4 legge già con il parser di pip.
- **Lockfile aperti due volte.** Di un `Gemfile.lock` Mercury legge una volta le versioni delle gemme dirette e una volta
  l'elenco dei rilasci. Lo stesso vale per `Cargo.lock`, `mix.lock`, `Package.resolved`, `packages.lock.json` e `uv.lock`.
  È lavoro ripetuto, senza conflitti trovati e senza una misura del tempo, e unirlo tocca sei regole e l'archivio
  distribuito. Pulito quando una scansione apre ogni lockfile una volta e il corpus dà gli stessi fatti.
- **`manager_files` senza un consumatore.** Per un `Chart.yaml` Mercury registra che il gestore `helmv3` lo riconosce, e
  nessun passo legge quella riga. Non cambia nessun risultato. Usarla per dire «file riconosciuto e non letto» aggiunge una
  lacuna a molti progetti e va prima misurata. Pulito quando un passo la legge, con un test su un file riconosciuto e non
  letto, oppure quando il campo sparisce da Mercury, da `stack.json` e dal [passo 3](architecture/steps/03-recognize-stack.md#mercury-inventory).

### 5b. Ingressi dai manifesti di rilascio (deciso dal proprietario il 28 novembre 2026)

- **Trigger di Cloud Build dichiarati in Terraform.** La [misura storica su Bank of Anthos](https://github.com/acaprino/daodan/blob/3e5513e9d43836af1997fa17a81bd8787339b722/benchmarks/system-map/README.md)
  riguardava anche Kubernetes e Skaffold, poi ripresi con Compose in T2.F. Per i trigger resta da valutare
  il lettore HCL di HashiCorp.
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

La [misura storica](https://github.com/acaprino/daodan/blob/3e5513e9d43836af1997fa17a81bd8787339b722/benchmarks/inference-audit/README.md)
ha trovato 7 legami su 11 per bulma e 12 su 15 per styled-components-website. Da riesaminare `.button` e il suo
CSS Module, `.fas`, `.algolia-content`, `#js-menu-toggle`, lo `<style>` dentro JSX e due variabili CSS di
`GlobalStyles.tsx`. Verificare se il compilatore o l’osservazione nel browser distinguono questi casi.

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
- **tree-sitter 0.26.0 presta la riga di un nodo** senza una sua copia, e chi la legge con `.row` può chiudere il processo
  ([regola 17](reference/tool-playbook.md#rules-that-came-from-mistakes)). Il prodotto la legge già per indice. Pulita = il pin
  a 0.26.1, e per indice anche `benchmarks/box-context/score.py`, `benchmarks/stack-coverage/audit.py` e
  `benchmarks/start-discovery/trees.py`.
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

La [review originale](https://github.com/acaprino/daodan/blob/18c13c697ee15127c0b1ca71730efdd49d10a1ad/docs/reviews/2026-11-29-backend-engine-review.md)
precede le correzioni degli indicizzatori Python e CSS e il ritiro di otto lettori di ingressi.
Prima di riprendere i rilievi seguenti, verificare quali si riproducono sulla revisione in esame.
I numeri si riferiscono alla review di novembre.

- **Bug minori e concorrenza residui negli analizzatori/recorder:** data race su `outside`/`table` in `daodan/core/dynamic/jvm_record/Recorder.java`; gestione `Failure:` su `step sdk` in `indexers/csharp.py`; offset UTF-16 in `indexers/java.py`; `lineOf` $O(L)$ e `runCatching` silenzioso in `indexers/KotlinAsk.kt`; regex `CGO` multilinea in `indexers/go.py`; `_closes()` su byte grezzi in `code_graph.py`; `go mod download` per singolo `go.mod` in `preparation.py` su workspace Go (`go.work`) con membri locali non pubblicati (`restore_failed`, ex D-273).
- **Riduzione regex residue sotto il tetto 580 e anti-overfitting:** proseguire la sostituzione delle `re.*` su codice/manifest (`indexers/css.py` 58, `build_units.py` 41, `comment_rewriter.py` 39, `review_roster.py` 31, `indexers/clang.py`+`clang_run.py` 18, `premap/mercury_ci.py`, `indexers/python.py` 12, `premap/compose.py` e `python_tests.py` 10); eliminare i riferimenti hardcoded a framework nel core (React/SvelteKit in `indexers/typescript.py` e `languages/javascript.py`, Firebase/Protobuf in `indexers/jvm.py`, 13 librerie CSS-in-JS in `css_typescript.js`, residui Tauri oltre `flows.link_facts`).
- **Split incrementale dei god-module >1.000 LOC e duplicazioni interne:** spezzare per responsabilità `container.py`, `indexers/css.py`, `semantic_store.py` (+ fusione con `semantic_index.py`), `snapshot.py`, `flows.py`, `premap/mercury_ci.py`, `app.py` e `mcp_service.py` (estrazione `facades/{analysis,project}`); unificare le 5 copie di `_ThreadLocalErrorHolder`, evitare le esecuzioni ridondanti di `build_units._read_units()` e valutare streaming/paginazione in `visual.py`/`app_view.py` su grafi ≥80k nodi.

### 8. Prove che aspettano la conversione da Modal

Dal 26 dicembre 2026 [Modal non si usa più](../AGENTS.md#prove-vere-su-github-actions-mai-su-modal-la-regola-del-proprietario-2026-12-26).
I [benchmark](../benchmarks/README.md) conservano misure, dati e codice per rileggerli.
I launcher rimossi e i parametri originali restano nella [revisione precedente alla pulizia](https://github.com/acaprino/daodan/tree/c3f116eca/benchmarks).
Quando serve una nuova misura si converte la prova per GitHub Actions. I container veri su Windows
e la finestra dell'App hanno già un [workflow](development.md#real-proofs).

**Esempio.** `tests/test_codebase_map_preparation.py` prova un vero pnpm solo dove c'è `MODAL_TASK_ID`, la variabile che mette Modal. Oggi pytest salta quel test ovunque, anche in `windows-containers.yml`. Una corsa verde di quella suite non dice nulla su pnpm.

- **I test dietro `MODAL_TASK_ID`** (`git grep MODAL_TASK_ID -- tests`), lanciati da `tests/modal_pytest.py`: gestori di pacchetti, browser, lettori CSS e clang, servizi, catalogo dei segreti. Eseguono codice fuori da Kiri: anche su GitHub Actions chiedono un container, mai il runner nudo. Solo le registrazioni di `tests/test_codebase_map_dynamic.py` usano il motore di Daodan. Con loro i test che cercano i programmi di quell'immagine: `test_codebase_map_components.py`, `test_codebase_map_css_graph.py` e le finestre di `test_codebase_map_dynamic_app.py`.
- **Le suite del motore**, lanciate da `tests/modal_engine_pytest.py`: su Windows partono già, ma [diverse sono rosse](../benchmarks/minimum-product/findings.md#tests-known-to-be-red) perché nessuno risponde alle loro richieste di rete. La conversione risponde «consenti una volta» per la sola analisi, con `egress.analysis(nome, allow_all_hosts=True)` come fa `tests/test_tool_progress.py`. Spegne anche il motore: `RealContainerSmokeTest` lo lascia acceso e la suite dopo lo trova occupato ([corsa](https://github.com/acaprino/daodan/actions/runs/51943984474)).
- **I test con un modello vero**, lanciati da `tests/modal_live_llm.py`: su Linux costruisce `mukade`, che le release pubblicano solo per Windows.
- **Le misure in attesa** includono il corpus e il pilota di `module-runtime`, i profili di `project-model`, le prove di `kiri-everywhere` e `zap-proxy`, i conteggi di `ui-flows-auth` e la prova di `review-recall`. I file `modal_*.py` rimasti contengono parte dell’esperimento o funzioni usate anche offline. La conversione riguarda solo l’esecuzione della prova che serve.
- **I registratori delle risposte degli strumenti**: `tests/fixtures/premap/**/record.py`, i due `tests/fixtures/http-wrapper*/record_index.py` e quello in fondo a `tests/test_codebase_map_preparation.py`. Partono solo in un container, e quello con gli strumenti lo costruiva `tests/modal_pytest.py`. I due `record_index.py` costruiscono il loro; `outputs/record.py --node` usa Kiri.

Resta da provare Kiri su un runner Ubuntu con cgroup v2 per le prove che richiedono Linux.
Il [confronto su Janura](../benchmarks/service-hosts/README.md) documenta già l’uso del gateway da GitHub Actions.

### 9. File che Stack Analyzer usa e l'inventario non gli passa

Il passo 1 raccoglie [i file chiesti dalle regole e dai lettori di Stack Analyzer e dai moduli di Daodan](adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md), da un solo registro.
La prova confronta le dichiarazioni e i segni restituiti dallo scanner direttamente e tramite l'inventario.
Il [passo 3](architecture/steps/03-recognize-stack.md#signs) conserva come menzioni i segni delle 16 cartelle
con almeno un file ammesso. La [misura sul corpus](../benchmarks/stack-coverage/README.md#directory-evidence)
distingue le tecnologie già dichiarate da quelle che comparirebbero per il solo nome di una cartella.

- **Gli host.** Non dipendono dall'inventario: i limiti sono dello scanner. Solo 36 regole su 1.388 hanno un host nel
  catalogo, 41 host in tutto: Stripe e Sentry non ne hanno. E il lettore
  (`mercury/src/rules/spec/hosts/index.ts`) cerca indirizzi solo nei sorgenti di 23 estensioni, nei modelli di
  `.env`, nei `.json` e negli `.yaml`, e solo se iniziano con `http://` o `https://`: non in `.toml`, `.ini`,
  `.properties`, `.xml`, `nginx.conf`, `.tf` o in uno script di shell. Questi limiti non si correggono nello scanner:
  il [piano degli indirizzi](plans/indirizzi-e-connessioni.md) porta la ricerca in Daodan (I1) e toglie gli host dal
  riconoscitore (I4). I file di configurazione senza lettore restano lì una lacuna dichiarata finché non ne hanno uno.

## Fermo o ritirato: non si rifà

| Che cosa | Perché | Fonte storica (ove omessa la revisione, `614c940`) |
| --- | --- | --- |
| I file che la pre-mappa esclude non si leggono (E1) | Toglierebbe 1.496 file veri, verso cui vanno 96 import | Pipeline, 8.3 |
| Radici e alias degli import da `tsc` | Su 25 progetti veri 0 import guadagnati e 110 persi | Pipeline, 8.3 |
| Un lettore dei soli dati di Linguist | 95 header C++ letti come C, da 8 a 48 s su file costruiti male | Linguaggio |
| Sorgente di Spring | Sulle applicazioni vere Noir dà lo stesso | Piano degli ingressi, 14a–14f |
| Django, FastAPI e Flask (ritirati il 9 dicembre 2026) | Con l’ambiente del passo dinamico Flask aggiunge 4 rotte sulle 443 di Noir. FastAPI non carica applicazioni. Django ne carica 1 su 3 e aggiunge 0 rotte. | [Misura](https://github.com/acaprino/daodan/blob/eab957ce93c32c33df69c566f13a6e62c8b6e82d/benchmarks/route-sources/README.md) e codice a `c2b1c175` |
| Lettore di Express e Hono dagli alberi (ritirato il 9 dicembre 2026) | Su Express confonde un middleware con il gestore in 1 caso su 20. Su Hono perde i prefissi di montaggio in tutti i 20 casi. Riaprire se i prefissi persi da Noir impediscono di legare rotta e chiamata. | [Misura](https://github.com/acaprino/daodan/blob/eab957ce93c32c33df69c566f13a6e62c8b6e82d/benchmarks/route-sources/README.md) e codice a `378b25e0` |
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

- **Risultati dei passi (`T1.E`).** Quali conteggi mostrare per i moduli e i punti di ingresso?
- **Testi del server (`T1.E`).** Quali cause e rimedi tradurre nell’App?
- **Consenso (`T1.E`).** Quando presentare le scelte di rete e container rispetto alla lettura iniziale?
- **Comandi CI (`T3.B.28`).** Quale fonte ufficiale identifica una suite senza un esecutore riconosciuto?
- **Comandi nell’App (`T3.B.8`).** Come confermare una proposta modificata o recuperarla dopo la rimozione?

Le scelte già delegate su icone di rotte e schermate (`T2.D.3`) e convivenza di script e convenzioni
(`T3.B.28`) si leggono nel [resoconto di novembre](https://github.com/acaprino/daodan/blob/bd836ebc9b9d836d649ec955ede5a2f369e98580/docs/backlog.md#domande-del-piano-di-refactoring-rimaste-senza-una-decisione-del-proprietario).

## Storico documenti rimossi

Le 19 spec e i 13 piani precedenti sono stati rimossi dal repository il 25 novembre 2026 e restano consultabili nella storia di git al commit `614c940` (`git show 614c940:docs/specs/<nome>.md`). Anche la spec monolitica `docs/specs/2026-11-25-refactoring-completo.md` da cui derivano i tre file attuali resta nella storia di git.

Il piano di refactoring a tranche (`docs/plans/refactoring.md`: T0–T3 verificati, 18 tranche su 19) e la fotografia `docs/plans/prodotto-minimo/stato-2026-12-20.md` sono stati rimossi il 25 dicembre 2026 e restano nella storia di git al commit `d83d58e78` (`git show d83d58e78:docs/plans/refactoring.md`). Della tranche rimasta, `T4.A`, il desktop Linux è in uso e Android e Windows stanno in «Superfici differite» qui sopra. Con lo stesso commit si rilegge la «Sequenza per le interfacce e l'avvio dei programmi» del 19 novembre 2026, tolta da `docs/roadmap.md`: le fasi 1 e 2 sono in uso e descritte nel [passo 4](architecture/steps/04-find-modules.md) e nel [passo 7](architecture/steps/07-run-and-observe.md), la fase 3 è in «Superfici differite».
