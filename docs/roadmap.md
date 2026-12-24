# Roadmap di Daodan

[← Indice](README.md#find-a-topic) · [Tecnologie supportate](technology-support.md) · [Interfacce e dispositivi](technology-support.md#interfaces-and-devices) · [Lavoro aperto](technology-support.md#open-work)

**Quali dipendenze Daodan riconosce, esegue e verifica?** La [matrice di copertura](plans/copertura-dipendenze.md)
elenca anche i gestori senza supporto, con lo stato per fase e le prove che mancano.

**Che cosa manca al prodotto minimo, e in che ordine?** Il [piano attivo](plans/prodotto-minimo/README.md)
segue 113 attività: le 63 del prodotto minimo (62 già completate al 24 dicembre, inclusa la [corsa unica di misura della candidata D28.6](../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026) su `fa44b825f`; resta il rilascio D28.5 dopo le correzioni puntuali `DR-D28` sui rilievi `R-0017`–`R-0023`) e le 50 successive. Il [registro](plans/prodotto-minimo/ciclo/registro.json)
riporta le prove raccolte, le dipendenze e le decisioni.
Il [collaudo della 0.0.7](../benchmarks/minimum-product/w0.md) chiude W0 per il commit del 21 dicembre e si ripete sulla release del prodotto minimo con il driver automatico della finestra Windows ripristinato in `release.yml` (DR-D30).
I cancelli di W2, W3 ([D07.9](../benchmarks/minimum-product/pilot.md#d079--classification-of-the-21-pilot-targets-and-candidate-run-profile)) e W4 sono stati rigiudicati su `fa44b825f` al giro 119 e attendono il lotto correttivo `DR-D28` prima del rilascio D28.5; sulla candidata passano
[3 suite su 15 e 1 avvio verificato su 6](../benchmarks/minimum-product/pilot.md#d286--candidate-pilot-and-20-call-measurement-at-fa44b825f-on-24-december-2026) sui quattro progetti completati del pilota (`lldap` al limite di `1.800 s`), `45/45` mappe dei moduli (`317/329` unità) e `2/2` flussi web guidati con controlli negativi.
La [revisione del 24 dicembre](plans/prodotto-minimo/piano.md#15-revisione-del-24-dicembre-2026) descrive la strada che resta, le sette [decisioni](plans/prodotto-minimo/piano.md#2-decisioni-tue) DR-D24–DR-D30 (tutte decise il 24 dicembre) e la corsa unica di candidatura [D28.6](plans/prodotto-minimo/piano.md#59a--d286--misurare-la-candidata-al-rilascio).

Per gli altri filoni lo stato di ogni voce si aggiorna nel [piano attivo di refactoring](plans/refactoring.md)
o nel [backlog differito](backlog.md). La [documentazione tecnica](architecture/README.md) descrive i passi in uso.

La tabella riassume lo stato attuale. Le [fasi del piano originario](#sequenza-per-le-interfacce-e-lavvio-dei-programmi)
descrivono anche ipotesi ancora da verificare. In ogni fase, codice, build, test e interfacce del progetto
analizzato girano esclusivamente nel [container di Daodan](overview/safety-model.md#in-the-container).

## Stato generale dei filoni

| Filone | Stato | Riferimento |
| --- | --- | --- |
| Inventario, gestori, strumenti di build, osservatori e avvisi di sicurezza | Copertura diversa per fase. Il passo 9 confronta npm, PyPI e crates.io e mostra anche i componenti esclusi dal confronto. Estensione analizzata e pianificata in nove fasi; ogni tecnologia nuova valuta la sua copertura di sicurezza come criterio di completamento ([regola](../AGENTS.md)) | [Stato, lacune e priorità](plans/copertura-dipendenze.md), [analisi del motore SCA](plans/analisi-motore-sca.md) |
| Mappa statica, moduli e stack per modulo | In uso | [Pipeline in nove passi](specs/pipeline-contract.md) |
| Indicizzatori per linguaggio nel container e passo dinamico sui test (`tests`) | In uso | [piano T2–T3](plans/refactoring.md), [architettura tecnica](architecture/README.md) |
| Flussi, mappa del sistema e grafo dei moduli dai flussi | In uso. Il passo 8 fornisce al modello i dati della scansione e li aggiorna dopo la verifica delle regole. Resta da misurare l’effetto sui flussi verificati | [Piano T2–T3](plans/refactoring.md) · [W7, contesto e prove](plans/prodotto-minimo/piano.md#69--d203--confrontare-la-mappa-generata-con-due-riferimenti-indipendenti) |
| Revisione dei 238 progetti di riferimento dai sorgenti originali | Revisione statica conclusa sui 238 casi, con controllo incrociato, terzo passaggio e verifiche L1–L4. Le schede documentano le lacune residue | [Esiti per progetto](plans/revisione-corpus.md) |
| Guida del progetto e decisioni di review | Proposta. Guida navigabile da grafo, flussi e schede, spiegazione Mxplain per singolo finding e cronologia delle scelte | [Specifica](specs/proposed/guida-e-review.md) · [Piano](plans/guida-e-review.md) |
| Ricetta di avvio: stato di ogni avvio prima dell'esecuzione, confrontato con l'esito | PR 1A, prima misura, PR 1B, stato nell’App, fase 4 (Kubernetes) e file mancanti dall’App fatti. Da confermare la fase 3, Dockerfile e Compose | [Piano](plans/ricetta-avvio.md) · [Specifica](specs/module-preparation-and-start.md#the-start-recipe) |
| Registro dell'esecuzione: albero delle chiamate, frontiere, conto di sistema e corsa HTTP | Proposto | [piano T3](plans/refactoring.md) |
| Esplorazione guidata delle UI nel passo 7 | Sperimentale. Su web e Tk, con un modello simulato, il registratore in Kiri ha collegato tre pressioni alle tre funzioni Python attese. Nell’analisi ordinaria il passo 7 segue uno script. | [Prova in Kiri](../benchmarks/ui-vision/step7.md#results) · [Prove con modelli reali](research/prompt-ui-tools.md#controllo-del-ciclo-mcp) · [Integrazione](plans/esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7) |
| Mappa del flusso UI/UX, una lente del grafo globale: schermate e stati osservati come nodi propri, azioni come frecce con la loro prova, collegati a codice, servizi e dati | Pianificata in W10, dopo il prodotto minimo. Serve a capire il flusso, non a progettarlo. Antidraw e FigCraft sono riferimenti per l'esperienza d'uso. La vista resta nell'App con i componenti di Sigrid | [Modello, D29.1](plans/prodotto-minimo/piano.md#99--d291--definire-il-modello-della-mappa-del-flusso-applicativo) · [Tela e valutazione di Antidraw, D29.3](plans/prodotto-minimo/piano.md#104--d293--aprire-la-mappa-del-flusso-in-una-tela-nellapp) |
| Riconoscimento di interfacce e comandi di build, test e avvio | Il registro associa le tecnologie ai tipi di interfaccia. Il passo 4 raccoglie i comandi dichiarati. Con un profilo IA configurato il modello pianifica i comandi nel passo 7. W3 verifica la base. Nel pilota il piano del modello non ha recuperato né perso obiettivi in tre coppie di corse; W7 decide se resta nel profilo. | [Catalogo UI](reference/stack-catalog.md#interfaces) · [Passo 4](architecture/steps/04-find-modules.md) · [Criterio per W3 e W7](plans/prodotto-minimo/piano.md#scoperta-dei-comandi-e-verifica-degli-esiti) |
| Esecuzione dinamica delle interfacce `web` e `webview` | In uso con Playwright per Chromium ed Electron e con WebKitGTK per Tauri. | [Superfici attive del passo 7](architecture/steps/07-run-and-observe.md#active-surfaces) |
| ZAP come proxy passivo in Kiri nella VM Linux | Nessuna superficie offre ancora la scelta di acquisire: Daodan legge le evidenze salvate. Verificati recupero della VM su casi sintetici, copie dei file previsti, query mascherate in errori e log, file del driver malformati, puntatori delle evidenze, conteggio degli scambi per visita e consegna al solo revisore del gestore. Il percorso isolato è collegato nel launcher per ogni app web, immagine o processo: in Kiri su Modal Flask ed Express, con e senza un servizio, arrivano a copertura completa con le funzioni lato server intatte, il canary non trova nulla e quattro guasti indotti non danno mai un'analisi pulita. Restano aperti la scelta nell'App e in MCP, le autorizzazioni dei servizi, i percorsi sensibili e il testo libero nei rapporti e il confronto sul campione di Z0 | [Specifica](specs/proposed/zap-passive-scan.md), [piano di implementazione](plans/zap-passive-scan.md) |
| Analisi white-hat: attacchi controllati all'app avviata in Kiri | Da fare dopo il prodotto minimo, nella wave W8. Prima di scrivere codice proprio si valutano due strumenti con agenti LLM, Decepticon e ARTEX. La nota propone di provare prima Decepticon. Nessuno dei due è stato provato | [Attività D30.1](plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat) · [Confronto fra i due](research/review-whitehat-tools.md#confronto) |
| Accessi e credenziali per ogni adattatore | In uso nell'App: la conversazione chiede le variabili che mancano a un avvio e l'utente e la password di un login web, e una cassaforte con password li conserva. Il login è provato su pagine di prova in un browser vero, non ancora su un progetto in Kiri. Proposti, fuori dal piano attivo: prima la via del progetto (sessione dai test Playwright, ambiente della CI) e le lacune degli altri strati, come `secret_not_given` | [Decisione](adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) · [Specifica](specs/proposed/access-and-credentials.md) |
| Desktop Linux, Android e Windows nativo | Desktop Linux attivo sugli avvii compatibili. La disponibilità dei controlli dipende dal toolkit. Android e Windows restano differiti. | [Lettori desktop](architecture/services/desktop-windows.md#readers) · [Piattaforme future](plans/esplorazione-ui-guidata-dall-ai.md#il-ponte-su-ogni-piattaforma) |
| Mappa del sistema a fine di ogni analisi, con il giro del modello sui resti | In uso: l'App, a fine passaggio, trova i legami e chiede la mappa al modello (`app._follow`); il plugin manda `system-mapper` a fine analisi | [piano T4](plans/refactoring.md) |

## Sequenza per le interfacce e l'avvio dei programmi

Le fasi 1 e 2 riportano il piano del 19 novembre 2026. Gli esempi, i conteggi del corpus e le lacune
si riferiscono a quella data. Per sapere quali interfacce Daodan può avviare oggi, consulta le
[superfici attive del passo 7](architecture/steps/07-run-and-observe.md#active-surfaces).

### Fase 1 — Riconoscimento statico di interfacce, `builds` e `starts`

Zero esecuzione di codice del progetto; verificato sui 180 progetti di `benchmarks/project-model` su Modal:

1. **Catalogo delle superfici:** campo `surface` e `type: "schermata"` sulle voci `web` e `webview` che `service-registry.json` ha già. Le voci desktop, Windows e Android, con i loro segni fuori dai gestori di pacchetti, entrano ciascuna con un caso reale nel corpus: oggi il corpus non ne ha.
2. **Comandi `builds` e `starts` legati a `toolchains`:** estrazione in `premap.json` dei comandi di build e di avvio (`start` e `dev`, `angular.json`, `tauri.conf.*`, `wails.json`, `pyproject.toml`, binari Cargo/.NET, `Dockerfile` e `Compose`), scegliendo l'esecutore effettivo (`npm`/`pnpm`/`yarn`/`bun`, `uv`/`poetry`, wrapper JVM) dalle `toolchains` e dai lockfile del modulo e calcolando `needs_build` quando l'avvio punta ad artefatti compilati non presenti nello snapshot.
3. **Interfaccia come nodo:** una schermata nasce da un ingresso (pagina dichiarata, pagina di un meta-framework, pagina che il codice incorpora o offre su una rotta), non da un manifesto. Servono due collegamenti che oggi mancano: ciò che un documento HTML carica e ciò che il codice incorpora. Sopra ogni interfaccia sta il dispositivo dedotto; guscio e pagina sono due nodi collegati. Lacune dichiarate: `interface_uncertain`, `entry_not_found`, `no_start_command`, `build_command_missing`, `port_not_declared`, `ui_execution_deferred:<surface>`.

### Fase 2 — Esecuzione `web` e `webview` nel container

1. **Albero delle chiamate e frontiere sui test esistenti**, come primo passo del [piano T3](plans/refactoring.md).
2. **Corsa `web`:** avvio del modulo tramite `builds` + `starts` nel pod dietro il firewall di Daodan (servizi CI accanto; `T1.F.3`) e navigazione delle pagine d'ingresso con **Playwright + Chromium headless** forniti da Daodan nel container, unendo gli scambi browser-server e le catene registrate.
3. **Corsa `webview` (Electron, Tauri, Wails):** avvio sotto `Xvfb` nel container Linux e collegamento dello stesso pilota browser alla webview dell'app (CDP per Electron, WebDriver per Tauri/Wails), osservando insieme vista web e processo nativo del guscio.

### Fase 3 — Desktop Linux e piattaforme differite

Il passo 7 distingue una piattaforma differita (`ui_execution_deferred:<surface>`) da una
finestra aperta senza controlli utilizzabili (`window_not_explored`). Gli scenari Android e
Windows qui sotto sono ipotesi. La scelta di un ambiente isolato per gli eseguibili Windows
resta [aperta](plans/esplorazione-ui-guidata-dall-ai.md#decisioni-per-alfio).

1. **Desktop Linux** (`surface: "desktop"`). Daodan avvia la finestra su uno schermo privato in Kiri.
   Il lettore Tk usa le API del toolkit. AT-SPI può leggere i controlli pubblicati da GTK e Qt.
   Il giro ordinario usa la prima lettura e, con il recorder Python, misura le pressioni richieste.
   La rilettura dopo ogni gesto e il clic guidato da un’immagine sono stati provati su
   [finestre sintetiche](../benchmarks/ui-vision/agent.md#live-results).
2. **Android (`surface: "android"` — Android SDK, React Native, Expo, Flutter/MAUI Android):**
   - Priorità ai target `web` o `desktop` Linux quando il modulo multipiattaforma (Flutter, Expo, Compose) li dichiara già, a costo zero emulatori.
   - Per i moduli solo-Android: su approvazione esplicita dell'utente (termini Android SDK + ~4 GB di download), riuso di `cmdline-tools` e `sdkmanager` già presenti in `daodan/core/preparation.py` per scaricare `emulator` e una system image headless (`-no-window -no-audio`) dentro il container/VM di Daodan. Richiede `/dev/kvm` esposto dal motore (Linux nativo, WSL 2 con nested virtualization attiva o VM Sandbox di Modal); dove `/dev/kvm` manca resta la lacuna dichiarata `kvm_unavailable`.
3. **Windows nativo (`surface: "windows"` — WinForms, WPF, WinUI 3, UWP):**
   - **Gradino leggero (`Wine + Xvfb`, ~500 MB, nessun KVM, su consenso utente):** per applicazioni `WinForms` e `WPF` compatibili sotto `.NET` + registratore Mono.Cecil di Daodan.
   - **Gradino completo per `WinUI 3` (`Windows App SDK`), `UWP` e `WPF` non retti da Wine (`dockur/windows`, MIT):** poiché nessun compatibility layer su Linux (`Wine 10`, `Proton`) implementa `DirectComposition`/DWM completi e `AppContainer` WinRT richiesti da `WinUI 3` e `UWP`, l'esecuzione userà una VM Windows 11 isolata in container Docker tramite QEMU/KVM (`dockur/windows`, puro codice MIT che non ridistribuisce Windows ma scarica automaticamente la ISO di valutazione ufficiale Microsoft dopo il consenso dell'utente). Richiede `/dev/kvm`, ~4 GB di RAM e una deroga esplicita dell'utente per ~25–32 GB di spazio disco; senza `/dev/kvm` o senza consenso resta lacuna dichiarata (`kvm_unavailable` / `approval_required`).
4. **macOS e iOS.** L’esecuzione di app native resta fuori perimetro. Il [catalogo](reference/stack-catalog.md#interfaces)
   può indicare iOS come destinazione di una tecnologia anche in assenza di un simulatore.
