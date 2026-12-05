# ZAP come proxy passivo dell'esplorazione

**Stato:** proposta, 28 novembre 2026; riscritta il 5 dicembre sul codice di `develop` (`c5b4c092`), con i punti d'aggancio in `run_and_observe` e il percorso fino a interfaccia e MCP. Nulla è applicato e nulla è stato provato nel container. È fuori dal piano attivo ([`docs/plans/refactoring.md`](../plans/refactoring.md)) e non è un requisito dell'[architettura](architettura.md): la voce che la tiene è nel [backlog](../backlog.md). Usa le parole dell'architettura (step, ingresso, lacuna, prova, risultato tecnico).

Daodan deve dare ai ruoli di sicurezza, e a chi guarda la mappa, la risposta effettiva del programma: intestazioni, cookie e ciò che arriva al client in caso di errore. Oggi `browser-security-auditor` e `secret-exposure-auditor` la dichiarano lacuna, perché dal codice non si legge.

## Comportamento attuale

- L'esplorazione è parte dello step `run_and_observe`. `dynamic/app.py` (`explore`, `observe`) la pianifica e la lancia con `dynamic/runner.py` (`run_processes`), in una corsa di container sola.
- Dentro il container `dynamic/explore.cjs` avvia l'app (`app.cjs`) e poi il pilota: Chromium (`browserPilot`), Electron o la webview di Tauri. Di ogni richiesta `fetch` o `xhr` tiene metodo e URL; intestazioni e cookie della risposta non li tiene.
- Dal container si esce solo attraverso il proxy di `egress`, che chiede l'approvazione per ogni host fuori dalla whitelist (architettura, «Uscita di rete con approvazione»).
- Ciò che l'esplorazione vede finisce in `explore-<n>.json`, poi in `observed-controls.json` (`dynamic.app.record`), da cui nascono gli ingressi osservati. Ciò che manca è una lacuna dello step.
- Il file `.daodan` ha già le tabelle `technical_records` (il risultato di uno strumento, con il suo payload), `evidence` (una prova, anche una posizione dentro un risultato tecnico) e `gaps`.
- `reviewer-common.md` ha già la classe di evidenza `tool-reported`.
- Nessun controllo sulle intestazioni esiste in Daodan. ZAP è stato valutato una volta, il 29 novembre, per riconoscere le pagine di accesso, e scartato: «un proxy in Java, troppo grande come dipendenza» (`docs/specs/2026-11-29-accessi-e-credenziali.md`, sezione 13).

## Proposta

### 1. Dove parte: nello step `run_and_observe`, solo con l'esplorazione

Motivo 1.

- ZAP parte solo nella corsa di esplorazione, solo per le app con pilota Chromium (superficie `web`) e solo quando è chiesto (sezione 6). La corsa dei test non lo ha.
- Con Electron e Tauri ZAP non parte: lacuna `passive_scan_not_piloted`, con il pilota.
- ZAP non esegue codice del progetto: riceve gli scambi del browser. Gira comunque nel container, mai sull'host, e la sua API ascolta solo lì.

### 2. Come arriva nel container

Motivo 2. Due modi, entrambi materiale ufficiale di ZAP; sceglie la prova 0, con la regola scritta prima della misura.

- **A. Servizio del pod.** L'immagine ufficiale `ghcr.io/zaproxy/zaproxy`, fissata per digest, come servizio accanto all'app: una voce in più fra quelle che `runner.run_processes` passa a `container.beside`, con `wait: "ports"` come `runner.image_service`. Comando: `zap.sh -daemon -silent -host 127.0.0.1 -port <porta>`.
- **B. Strumento della preparazione.** Il pacchetto multipiattaforma di ZAP, scaricato e verificato per sha256 come il browser (`preparation.fetched`), con il JDK 17 di Temurin che Daodan già scarica e verifica per `scip-java` (`preparation.TEMURIN`); lo avvia `explore.cjs` nello stesso container, prima dell'app.
- In tutti e due i casi `-silent` vieta a ZAP ogni richiesta non chiesta, e la porta la sceglie Daodan fuori da quelle che l'app dichiara.

### 3. Che cosa attraversa ZAP

Motivo 3.

- Solo l'origine dell'app. Le richieste del browser verso l'app (`localhost:<porta>`) passano da ZAP; tutte le altre continuano a uscire dal proxy di `egress`, come oggi.
- Così ZAP non intercetta TLS, non serve il suo certificato, e whitelist e approvazioni di `egress` non cambiano.
- L'esplorazione non cambia: stessi semi, stessi controlli, stesso tetto di passi. ZAP scansiona in modo passivo ogni messaggio che lo attraversa, senza modificarlo: è il suo comportamento predefinito. Nessuno spider, nessuno spider AJAX, nessuna scansione attiva.
- Il modo di dire a Chromium «l'app da ZAP, il resto da `egress`» è da provare (prova 0): Chromium salta il proxy per `localhost` se non glielo si vieta.

### 4. Dagli avvisi al file

Motivo 4.

- A esplorazione finita `explore.cjs` aspetta che la coda della scansione passiva sia vuota (`/JSON/pscan/view/recordsToScan/`), entro un limite, poi legge gli avvisi dell'origine dell'app (`/JSON/alert/view/alerts/`, parametro `baseurl`) e li scrive in `zap-<n>.json`, accanto a `explore-<n>.json`.
- Di ogni avviso si tengono: riferimento della regola, nome, rischio, confidenza, URL, parametro, evidenza, CWE. Nessun corpo di richiesta o di risposta. I valori dei `.env` sono mascherati come nel resto della corsa (`container.masker`).
- Nessun filtro di Daodan sulle regole: l'elenco è quello delle regole `release` di ZAP. Un avviso senza senso su `http://localhost` si toglie solo dopo averlo misurato (prova 4), con la regola e il motivo accanto.
- Lacune dello step, ognuna con la causa: `passive_scan_not_started` (ZAP non ha risposto sulla sua porta, con la coda del suo log), `passive_scan_not_finished` (coda non vuota al limite, con i messaggi rimasti), `passive_scan_not_piloted`.

### 5. Dal file alla mappa, all'interfaccia, a MCP e alla review

Motivo 5. Nessuna tabella, specie di nodo o schermata nuova.

- **File di progetto.** `dynamic.app.record` tiene gli avvisi come un risultato tecnico per app (`technical_records`: strumento `zap`, versione, payload). Ogni avviso diventa una prova (`evidence`) dell'ingresso che il suo URL esercita, cioè della rotta o della pagina, e punta alla sua posizione dentro il risultato. Un avviso non è un nodo. Le lacune vanno in `gaps`, con l'app come oggetto.
- **Un URL senza ingresso** (una rotta che la mappa non ha) resta nel risultato tecnico e conta in una lacuna `alert_without_entry`: non si inventa un nodo.
- **Interfaccia.** La pagina dello step `run_and_observe` mostra, per ogni app esplorata, quanti avvisi per rischio, accanto ai conteggi dell'esplorazione. Nel dettaglio di un nodo la sezione «Evidenze», che c'è già, elenca gli avvisi del nodo: nome, rischio, URL. Le lacune stanno dove stanno le altre. Da fare: oggi una prova si mostra come `percorso:riga`; quella che punta dentro un risultato tecnico ha bisogno della sua etichetta. Solo componenti di Sigrid.
- **MCP.** Nessuno strumento nuovo: gli avvisi arrivano con le prove del nodo, dagli strumenti che già leggono un nodo e un ingresso, e le lacune con le altre lacune. L'avanzamento passa dal giornale dello step, quindi da `daodan://project/live`, come per ogni altro adattatore. Quale strumento restituisce oggi le prove di un ingresso è da accertare sul codice prima del piano.
- **Review.** Gli avvisi entrano nel pacchetto di evidenze del revisore il cui perimetro contiene il gestore dell'ingresso, con classe `tool-reported`. Un avviso è un indizio: il ruolo deve ancora mostrare il contesto che espone dati o permette l'azione, come già chiede `browser-security-auditor`.
- **L'assenza di avvisi non assolve.** Un ingresso non esercitato non ha avvisi; lo dicono le lacune dell'esplorazione (`explore_cap`, `explore_page_failed`, `page_without_controls`, `login_not_passed`).

### 6. Quando gira

Motivo 6.

- Spento finché nessuno lo chiede. Lo accende una scelta del progetto per lo step `run_and_observe`, tenuta dove stanno le altre scelte di ciò che gira (`command_choice`), dall'interfaccia o da MCP.
- Spento, lo step non scarica nulla di ZAP e non scrive lacune di ZAP.

## Limiti

- Si vedono le intestazioni del programma, non quelle di proxy, CDN o edge che stanno dopo.
- Su HTTP in chiaro le regole che riguardano TLS non dicono nulla del rilascio.
- Le pagine dietro un accesso non passano da ZAP finché l'esplorazione non le passa (`login_not_passed`).
- La scansione passiva non prova che un difetto è sfruttabile.
- Le risposte che la pagina riceve da altre origini non sono scansionate.
- ZAP è Java: memoria e tempo di avvio si sommano a quelli dell'app.

## Prova

Parametri, soglie e regole di decisione nel README del benchmark, scritti prima di ogni misura. Gira su Modal.

0. **Prima del codice, nel container:** ciò che la documentazione ufficiale letta non dà, e la scelta fra A e B.
   - Chromium manda a ZAP le richieste a `localhost`, e con quale regola del proxy le altre vanno a `egress`.
   - Il nome delle chiavi di un avviso nella risposta JSON dell'API, e se l'API chiede una chiave a chi chiama dallo stesso container.
   - L'avvio di ZAP con `-silent` dietro il proxy di `egress`: nessuna richiesta arriva al proxy.
   - A contro B: megabyte scaricati, secondi di avvio, RAM di picco. `ghcr.io` non è fra gli host canonici di `egress`: con A il primo scaricamento chiede l'approvazione. È la misura che risponde all'obiezione del 29 novembre sul peso.
   - Per B: il pacchetto multipiattaforma che ZAP pubblica, il suo sha256 e la versione di Java che chiede.
   - La licenza di ZAP e delle sue regole, dalla sua distribuzione.
1. **Fedeltà:** un'app di prova scritta per questo, con semi (nessuna CSP, cookie di sessione senza `HttpOnly`, traccia dell'errore nella risposta) ed esche (la stessa pagina con l'intestazione corretta). Ogni seme ha il suo avviso sul nodo del suo ingresso e nessuna esca ne ha uno.
2. **L'esplorazione non cambia:** stessi controlli premuti e stesse funzioni osservate con e senza ZAP.
3. **Costo:** secondi di avvio, RAM di picco, durata dell'esplorazione con e senza.
4. **Rumore, su più progetti:** sui progetti di `benchmarks/project-model` che l'esplorazione già apre, avvisi per regola. Una regola si toglie solo se è senza senso su più progetti, non su uno (regola «niente overfitting» di `AGENTS.md`).
5. **Isolamento:** nessuna richiesta di ZAP arriva al proxy di `egress`; sull'host nessun file e nessuna porta.
6. **Fino in fondo:** dal prodotto, su container reale, un avviso si legge nel dettaglio del nodo, dallo strumento MCP e nel pacchetto di un revisore.

## Motivi delle scelte

Nessuna è misurata.

1. **Solo esplorazione, solo Chromium** (1). Perché: a ZAP serve un'app avviata e un browser che la attraversa, e solo `run_and_observe` li ha. Electron e la webview di Tauri hanno ciascuno il suo modo di impostare un proxy: entrano con un caso misurato. Scartato: ZAP in ogni corsa.
2. **A o B, decisi dalla misura** (2). Perché: A è il confezionamento ufficiale e tiene ZAP in un container suo; B segue il modo in cui Daodan porta già il browser, verificato per sha256, e non chiede un host nuovo a `egress`. Il peso è l'obiezione già fatta a ZAP: decide il numero.
3. **Solo l'origine dell'app** (3). Perché: mandare tutto da ZAP vorrebbe dire decifrare il TLS degli altri host e spostare su ZAP il confine che oggi è di `egress`. Scartato: ZAP con `egress` come proxy a monte.
4. **Gli avvisi dall'API, senza filtri** (4). Perché: una chiamata sola, e ogni filtro è una regola di Daodan da mantenere. Da confrontare, nella prova 0, con il job `report` dell'Automation Framework (`traditional-json`, `sarif-json`).
5. **Prove di un nodo, non nodi** (5). Perché: il file di progetto ha già risultati tecnici, prove e lacune, e l'interfaccia mostra già le evidenze di un nodo. Scartato: una specie di nodo «avviso», una tabella o una schermata nuova, uno strumento MCP dedicato.
6. **Spento finché non è chiesto** (6). Perché: costa un download e un processo Java a ogni esplorazione, e serve solo a chi guarda la sicurezza. Scartato: sempre acceso.
7. **ZAP, non regole di Daodan.** Perché: è la regola d'oro di `AGENTS.md`. Scartato: leggere le intestazioni da Playwright e giudicarle con regole scritte a mano. **Proxy dell'esplorazione, non spider di ZAP:** l'esplorazione legge i controlli dall'albero di accessibilità e dice quali funzioni partono; lo spider no.

## Da decidere

- **La scansione attiva.** Fuori da questa spec: attacca davvero l'app. Chiede una decisione esplicita del proprietario e una spec sua.
- **L'import OpenAPI di ZAP** per gli ingressi con parametri o corpo: si valuta dopo la prova 1.
- **Se la review lo accende da sola** quando ha un ruolo di sicurezza nel roster, o se resta solo la scelta del progetto (sezione 6).

**Per modificare questa spec:** un requisito in più solo per un'esigenza obbligatoria o un esito sbagliato riproducibile.
