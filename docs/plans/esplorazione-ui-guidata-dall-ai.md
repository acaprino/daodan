# Esplorazione delle UI guidata dall'AI: proposta e punti aperti

Proposta, stato al **16 dicembre 2026** · [Roadmap generale](../roadmap.md)

## In breve

Il modello guida l'esplorazione, ma non parla mai direttamente con gli strumenti della piattaforma (Playwright MCP per il web) né con il container: Daodan sta in mezzo con un solo server MCP, in Python, uguale per ogni piattaforma, e un adattatore per ciascuna. Il server espone al modello solo gli strumenti ammessi; la sessione dietro di lui controlla ogni azione, maschera le risposte, registra tutto per rigiocarlo senza modello e porta alla persona le richieste di input (login, codici, segreti mancanti).

Dentro Kiri gira un relay piccolo che ospita nel suo processo il server MCP di Playwright del playwright-core già fissato, gli passa il browser aperto da Daodan e mette le marche dei recorder prima e dopo ogni azione. La stessa forma vale per il desktop Linux (AT-SPI), poi per Android e Windows con i server MCP già pronti di ciascun mondo.

Stima del codice nuovo: circa 1.035 righe più 300 di test per web e desktop, senza il trasporto per l’host Windows, la fase ZAP e l’autenticazione del relay. È una stima, non una misura, e i buchi della sezione «Buchi trovati dalla revisione» la fanno crescere.

Sono state confrontate tre architetture indipendenti (minima, controllo, copertura). Ha vinto «controllo», con innesti dalle altre due: il relay sottile e il replay con locator da «minima», la misura con regole scritte prima e il lettore Tk tenuto da «copertura».

## Architettura

Il modello vede un solo server MCP di Daodan, scritto in Python, con gli stessi strumenti su ogni piattaforma. Dietro il server una sessione UI, che vive quanto l’analisi, governa gli adattatori: regole, maschere, budget, registro e replay stanno lì una volta sola. Daodan è server MCP verso il modello e client MCP verso gli adattatori, con il client ufficiale dell’SDK `mcp` 2.3.0, già nel lockfile. Mukade avvia il server a ogni domanda, quindi quello di `mcp_server.py` resta un fronte sottile che parla alla sessione su un canale locale. Playwright MCP è il primo adattatore concreto; il lettore desktop Linux (AT-SPI e Tk) è il secondo, perché esiste già.

```mermaid
flowchart TD
  subgraph Host["Host"]
    M["Modello via Mukade"]
    F["Server MCP di Daodan<br/>un fronte per ogni domanda, mcp_server.py"]
    S["Sessione UI dell'analisi<br/>regole, maschere, budget, registro, replay<br/>richieste alla persona, client MCP"]
    A["App"]
    G["Grafo di Daodan"]
  end
  subgraph Iso["Kiri e VM: qui gira il progetto"]
    W["Web, il primo<br/>Playwright MCP più explore.cjs<br/>nel relay in Kiri"]
    D["Desktop Linux<br/>AT-SPI e lettore Tk, in Kiri"]
    MO["Mobile<br/>Appium MCP o mobile-mcp, da scegliere"]
    WI["Windows<br/>UI Automation in una VM, decisione aperta"]
    REC["Recorder accanto all'app<br/>marche e copertura per ogni azione"]
  end
  M -->|solo strumenti ammessi| F
  F -->|canale locale| S
  A <-->|richieste| S
  S -->|registro| G
  S -->|MCP| W
  S -->|MCP| D
  S -.->|MCP| MO
  S -.->|MCP| WI
  W -.-> REC
  D -.-> REC
  REC -->|il record torna alla sessione| S
  classDef todo stroke-dasharray: 5 5
  class MO,WI todo
```

*Bordo tratteggiato: adattatore non ancora costruito. Il grafo riceve solo ciò che i recorder hanno visto.*

Il modello vede solo il server MCP di Daodan. La sessione UI, sull'host, controlla e registra ogni azione e porta le richieste alla persona nell'App; ogni adattatore, nell’ambiente isolato, guida la sua piattaforma e segna gli intervalli per i recorder.

| Pezzo | Dove gira | Righe |
| --- | --- | --- |
| Fronte: verbi `ui_*` in `mcp_server.py`, esposti solo con `--ui-session` | host | 70 |
| Sessione UI `dynamic/ui_session.py`: regole, maschere, budget, registro | host | 260 |
| Mappa dei verbi sugli strumenti di ogni adattatore, `dynamic/ui_adapters.py` | host | 60 |
| Replay sulla sessione, per identità, da un avvio pulito dell’app | host | 80 |
| Richieste alla persona e stato del piano | host | 100 |
| Pannello delle richieste nell'App | interfaccia | 120 |
| Cablaggio in `app.py` ed `engines.py`, prompt | host | 80 |
| Relay `ui_relay.cjs`: server MCP verso la sessione, Playwright MCP sul browser di Daodan, lettura desktop | Kiri | 220 |
| Modifiche a `explore.cjs`, usato come libreria | Kiri | 25 |
| `exec` con stdin in `container.py` | host | 20 |
| **Totale** |  | **1.035** |

Più circa 300 righe di test. Fuori dalla stima: il trasporto per l’host Windows, la fase ZAP con il browser separato e l’autenticazione del canale del relay (sotto, in Buchi nuovi).

### Gli strumenti del modello

Il modello vede sempre gli stessi verbi. Ogni adattatore dichiara quali sa fare, e un verbo che l’adattatore non ha non viene esposto.

| Strumento | Cosa fa | Web (Playwright MCP) | Desktop Linux |
| --- | --- | --- | --- |
| `ui_snapshot` | Legge la schermata nel formato nativo dell’adattatore, con un id di snapshot | `browser_snapshot` | lettore AT-SPI o Tk |
| `ui_click` | Attiva un controllo per riferimento | `browser_click` | press del lettore, un controllo alla volta |
| `ui_fill` | Scrive un testo, o il nome di un segreto che la sessione risolve senza mostrarlo | `browser_fill_form` | da misurare |
| `ui_select` | Sceglie un valore | `browser_select_option`, solo select nativi | da misurare |
| `ui_navigate` | Va a un indirizzo della stessa origine | `browser_navigate` | no |
| `ui_back` | Torna indietro | `browser_navigate_back` | no |
| `ui_key` | Preme un tasto da un insieme chiuso, anche per scorrere | `browser_press_key` | da fare |
| `ui_dialog` | Risponde a un dialogo che blocca la pagina | `browser_handle_dialog` | il dialogo è una finestra come le altre |
| `ui_upload` | Carica un file di prova preparato da Daodan | `browser_file_upload` | no |
| `ui_need` | Chiede alla persona un dato, un login o un consenso | sessione | sessione |
| `ui_goals` | Dice quali obiettivi mancano, con le spunte dei recorder | sessione | sessione |

Mobile e Windows non hanno ancora un adattatore: le loro colonne si aggiungono quando si sceglie lo strumento (vedi Decisioni per Alfio).

### Scelte del disegno

- **Un fronte per ogni domanda, una sessione per l’analisi.** Mukade avvia e chiude il server stdio a ogni domanda (`engines.py:850-859`). Il server di `mcp_server.py` resta quindi un fronte sottile, e la sessione, con browser, registro e budget, vive nel processo del passo 7.
- **I verbi `ui_*` esistono solo nella sessione di esplorazione.** Il fronte li registra con `expose` solo con `--ui-session`, e `--allow-tools` fa da cancello per le capacità: un nome sconosciuto è rifiutato (`mcp_server.py:326-329`). Oggi il server di default espone tutto (`mcp_server.py:343-344`).
- **Snapshot nel formato nativo.** Nessuna normalizzazione tra piattaforme: l’albero ARIA di Playwright e quello di AT-SPI restano come sono, dentro una busta comune con l’id di snapshot e il nome dell’adattatore.
- **`ui_coverage` confluisce in `ui_goals`.** Nelle prove di ui-probe il braccio M ha passato al modello eventi HTTP, conteggi SQLite e frame CDP, cioè i segnali dell’oracolo. Il modello vede solo quali obiettivi mancano; siti, HTTP, database e CDP restano alla sessione.
- **Funzioni della piattaforma solo come verbi di Daodan.** Nessun passaggio diretto degli strumenti dell’adattatore: Playwright MCP ha `browser_evaluate` e `browser_run_code_unsafe`, che non si spengono, e Windows-MCP ha PowerShell, registro e file system. Un verbo nuovo entra quando serve su almeno due progetti.
- **L’adattatore è codice dal lato isolato.** Gira nel relay in Kiri, segna ogni azione per i recorder e mette il record in `_meta.daodan` del risultato; la sessione lo sposta nel registro e lo toglie prima che arrivi al modello. Il replay avviene sulla sessione, per identità (ruolo, nome, tipo, occorrenza), da un avvio pulito dell’app.

### Già misurato nelle prove di ui-probe

| Prova | Risultato | Cosa ne ricaviamo |
| --- | --- | --- |
| R0, trasporto | 600 eco su 600, mediana circa 0,1 ms | Il canale regge; misurato con righe JSON, non ancora con messaggi MCP |
| Playwright MCP 1.64.1 con il browser fissato | 7 chiamate su 7 | I riferimenti arrivano con `browser_snapshot` esplicito, non dentro `browser_navigate`; nessuna fuga della fixture |
| Marche del recorder Bun | 0 a riposo, 0 nel riempire, 33 al clic | Il recorder vede il lavoro del server solo dove l’azione lo produce |
| Replay per identità | Uguale al braccio D | L’identità basta per rigiocare |
| Contatore su 40 giri | Inconcludente | Timeout del gateway Janura e limiti di Modal |
| `shared.cjs`, Playwright MCP sul contesto del relay | Non eseguita | È la via scelta: va provata per prima |

### Cosa misurare prima di scrivere codice

1. `shared.cjs`: Playwright MCP con `createConnection` sul contesto del relay, sul browser fissato.
2. R0 con messaggi MCP veri, anche dall’host Windows attraverso `wsl.exe`.
3. I 40 giri su un endpoint che risponde.
4. Una prima sessione del modello su ConvertX, confrontata con il braccio P.

Tutte su Modal, avviate a mano.

### Buchi nuovi

- **Trasporto sull’host Windows.** Kiri gira in WSL2 e sull’host Windows `socketserver` non ha socket Unix: il canale tra fronte e sessione deve funzionare anche lì.
- **Fiducia nel canale del relay.** Il codice del progetto gira nello stesso container con lo stesso utente, e il relay accetta il primo che si collega su un percorso fisso in `/tmp`: potrebbe falsare snapshot e copertura. Serve un segreto per sessione o un percorso che il progetto non può scrivere.
- **ZAP.** Con ZAP passivo il browser gira in una fase separata, senza l’app (`app.py:421-424`, `passive_run.py`), e le marche arrivano via TCP: la sessione UI deve reggere anche quella fase, e oggi non è previsto.
- **Maschere.** `secret_mask.tool_result` svuota l’intero risultato quando è ambiguo (`secret_mask.py:239-241`): con snapshot lunghi può accecare il modello.
- **Due letture.** Con `_meta.json` Playwright MCP restituisce solo il JSON: snapshot e record chiedono due letture.
- **Un controllo alla volta sul desktop.** `pressWindow` lavora a lotti; per `ui_click` va esportato `askReader` (`window_reader.py:105-120`, `window_tk.py:177-202`).

## Il ponte su ogni piattaforma

Il ponte è un solo programma, uguale su ogni piattaforma, e la parte che legge e preme sulla UI non la scriviamo noi: è il server MCP ufficiale di ciascun mondo.

La catena ha tre anelli: l'AI parla con Daodan tramite Mukade, Daodan parla con il ponte, il ponte parla con l'app. L'AI non parla mai direttamente con il container: lì gira il codice del progetto, senza chiave del modello e senza rete libera.

**Cosa fa il ponte, ovunque**

1. Avvia il server MCP ufficiale della piattaforma.
2. Passa i messaggi MCP tra quel server e Daodan, senza un protocollo nostro.
3. Segna inizio e fine di ogni azione per i recorder.
4. Scrive il registro delle azioni e segnala i blocchi (login, dialogo, host).

**Cosa passa sul ponte**: all'andata un'azione da una lista chiusa (clic su un ref, scrivi un segreto per nome, vai a una rotta, leggi la pagina); al ritorno l'esito, la pagina nuova, le chiamate registrate nell'intervallo e gli eventuali blocchi. Mai script scritti dall'AI: se un'azione non basta si aggiunge un verbo alla lista.

| Ambiente | Server ufficiale | Dove gira il ponte |
| --- | --- | --- |
| Web | Playwright MCP, già nel playwright-core fissato | container Kiri Linux |
| Desktop Linux | lettore AT-SPI di Daodan, lettore Tk congelato | container Kiri Linux |
| Android | mobile-mcp o appium-mcp (Apache-2.0) | accanto all'emulatore, via adb, non dentro il telefono |
| Windows | Windows-MCP (MIT) o FlaUI | dentro una VM: i container Windows non hanno GUI |

Il ponte è un processo per analisi, non un daemon fisso: nasce e muore con l'analisi, quindi non c'è un servizio permanente da mantenere e proteggere sulla macchina della persona. Il canale tra Daodan e il ponte oggi non esiste: Daodan parla con il container solo con `cp -` e polling o con `exec`, e `exec -i` oggi non passa l'input (`container.py:343-346`).

## Cosa resta di explore.cjs

Le cinque capacità di `explore.cjs` restano tutte, perché Playwright MCP guida lo stesso browser che apre Daodan. Il relay è un solo processo Node nel container: usa `explore.cjs` come libreria e ospita il server MCP con `createConnection(config, contextGetter)`. È la funzione del `playwright-core` 1.64.1 già fissato che anche `@playwright/mcp` riesporta (`coreBundle.js:76161-76176`). Daodan apre il browser e strumenta la pagina; MCP riceve quel contesto, non lancia nulla e clicca sulle stesse pagine (`coreBundle.js:76168`, `:66452`).

| Capacità | Oggi in `explore.cjs` | Con Playwright MCP |
| --- | --- | --- |
| Attribuzione dei gestori | Breakpoint CDP su `click` e `submit`, blackbox delle dipendenze, source map (`explore.cjs:486-496`, `:602-617`) | Stesso codice nel relay, attorno a ogni azione. MCP non usa Debugger né Profiler, quindi non interferisce. I gestori di digitazione e scelta restano fuori: si decide dopo la misura |
| Copertura V8 per azione | Presa prima e dopo ogni clic, meno la pagina ferma (`explore.cjs:223-250`, `:607-615`) | Uguale, con un solo lettore della copertura e solo sulla scheda corrente di MCP |
| ZAP | Proxy al lancio di Chromium e HMAC degli scambi (`explore.cjs:34-53`, `:254-256`) | Invariato: il proxy è del browser di Daodan. Quello di MCP non si usa |
| Browser fissato | chrome-headless-shell 1248 di Playwright 1.64.1 (`app.py:80-88`) | Invariato: su questa via MCP non lancia browser. Nessuna dipendenza nuova; serve una riga in `docs/upstream-gaps.md` con un test fissato su `app.PLAYWRIGHT`, perché `lib/coreBundle` è un percorso interno |
| Osservazione e registrazione | Marche dei recorder attorno a ogni clic e `explore-<n>.json` (`explore.cjs:413-465`, `:706-712`) | Il relay vede ogni `tools/call`: marca, misura e aggiunge il record al risultato. Lo stesso `explore-<n>.json` serve al replay; i lettori sull’host non cambiano |
| Rilevamento dei login | `login_wall.cjs` su ogni pagina (`explore.cjs:484`, `:546-548`) | Invariato su ogni pagina del contesto. Il giudizio arriva dopo ogni azione che cambia lo snapshot, anche senza cambio di URL |

**Il giro attorno a ogni azione**

1. Il relay riceve la chiamata e controlla che il bersaglio non porti fuori dall’app.
2. Arma i breakpoint, prende la copertura e mette la prima marca.
3. Passa la chiamata a MCP.
4. Disarma, aspetta che la pagina si fermi e mette la seconda marca.
5. Legge gestore, chiamate, login e scambi, e li aggiunge alla risposta, mascherati.

**Cosa va cambiato perché funzioni** (letto nel codice, niente eseguito)

- **Canale.** `exec -i` non raggiunge lo stdio del relay (`runner.py:410`, `container.py:1529-1530`). Il relay serve MCP su un socket Unix nel container e `exec -i` fa solo da tubo.
- **Ref.** Ogni snapshot del relay sostituisce la tabella dei ref di MCP. Il relay legge solo dopo l’azione, e `explore.cjs:557` passa alla modalità `ai`.
- **Ordine.** Il contesto si apre subito, non alla prima chiamata, così breakpoint e copertura esistono prima della prima azione.
- **Dialoghi.** Un dialogo lasciato al modello blocca le letture del relay: il relay legge solo senza stati modali aperti.
- **Sicurezza.** Il relay toglie `_meta` dagli argomenti, altrimenti `browser_file_upload` legge `/work/secret`. Maschera i segreti nel record che aggiunge e intercetta i propri errori, che MCP mostrerebbe al modello.

**Cosa si perde**

- Tauri nel modo AI: Playwright MCP non guida WebKitGTK (`webkit.cjs:6-7`). Resta il giro scritto, con una lacuna dichiarata.
- La pressione di ogni controllo, un contesto nuovo per ogni clic e i 4 lavoratori in parallelo. La sessione è una, con stato, un’azione alla volta. Il gestore resta esatto, ma le chiamate possono contenere lavoro tardivo dell’azione prima: i numeri non si confrontano direttamente con quelli di oggi.
- Electron dovrebbe funzionare con `electronApp.context()`, ma non è provato e Playwright lo dà come sperimentale.

Stima, non misura: relay circa 220 righe, con il server MCP verso la sessione e la lettura desktop; in `explore.cjs` circa 25 righe nette cambiate e 60 spostate, con un `bracket()` condiviso dal giro scritto e dal relay; test circa 150, solo in CI o su Modal. Il canale su socket dal lato host non è ancora stimato.

## Contesto GUI dato all'AI

L'AI riceve un pacchetto di al massimo 20.000 caratteri costruito solo con ciò che Daodan sa già, senza nuovi lettori statici.

- App, superficie e origine; rotte con metodo e path.
- Checklist dei candidati non ancora coperti: id, etichetta o la sua mancanza, evento, forma, gestore, sito, proprietario, lambda comprese (`handler_source: inline`).
- Controlli già osservati.
- I NOMI dei segreti disponibili e la loro fonte, mai i valori.
- Budget residuo di azioni.

Il testo che la pagina mostra entra in un campo marcato «non fidato». Tipo di campo, obbligatorietà e placeholder li legge il modello dallo snapshot vivo, non da Daodan.

Limiti noti di quello che Daodan sa staticamente:

- Le righe `desktop:` confermate da SCIP non hanno etichetta né evento: il codice le aggiunge prima di leggere l'etichetta (`entries.py:368-376`).
- Tipi dei campi, campi obbligatori, validatori, finestre e dialoghi non sono noti; un controllo non è un nodo del grafo e una schermata desktop è un file sorgente (`visual.py:759-842`).
- I 542 candidati non stanno in 20.000 caratteri (porcupine ne ha 156, suncal 286): vanno paginati, e `codebase_map_flows` pagina già.
- Lo snapshot di Playwright segna `required` e `placeholder` ma non il tipo HTML, quindi non distingue un campo password: quel dato oggi viene da `login_wall.cjs`.

## Il ciclo di esplorazione

Daodan non dice all'AI «esplora»: le dà una lista di cose da raggiungere e dopo ogni azione le dice che cosa ha raggiunto.

1. **Daodan prepara il compito**: la checklist del grafo statico (gestori non coperti con etichetta, evento e schermata), i flussi noti, le rotte, i nomi dei segreti, il budget di azioni.
2. **L'AI sceglie un obiettivo** dalla lista, ad esempio «il pulsante Salva in Impostazioni», e lo dichiara.
3. **L'AI agisce** con gli strumenti del server di Daodan: leggi la schermata, clic, scrivi, scegli, vai, indietro. I dati da inserire li decide lei da etichette, placeholder ed errori di validazione; per i segreti passa solo il nome.
4. **Daodan risponde dopo ogni azione** con la pagina nuova, i gestori che i recorder hanno visto girare in quell'intervallo, spuntati dalla lista, e il budget residuo.
5. **Se è bloccata** chiama `ui_need`. Daodan cerca il valore nel progetto o lo chiede alla persona; intanto l'AI passa a un altro obiettivo.
6. **Si ferma** quando la lista è finita, il budget è esaurito o due azioni di fila non cambiano nulla.

Il grafo statico dice dove andare, l'AI capisce come arrivarci e che cosa scrivere. La spunta la mettono i recorder, mai l'AI. La traccia si rigioca senza AI: alla seconda analisi il modello interviene solo dove il replay diverge.

## Blocchi, login e input della persona

Un blocco arriva a Daodan da tre fonti e si chiede alla persona solo quando il progetto non dà già il valore.

**Fonti del blocco**

- Il relay: risposta HTTP non 2xx, dialogo modale aperto, muro di login letto da `login_wall.cjs`.
- Il proxy: un host esterno trattenuto, come oggi.
- Il modello: uno strumento nuovo, `ui_need {kind: login | credential | otp | input | choice | file | blocked, names, field_refs, reason}`. Risponde solo con uno stato (`available`, `asked`, `declined`, `not_passable`), mai con valori.

**Ordine di risoluzione**

1. La via del progetto: variabili d'ambiente, file env, valori già dati, keyring.
2. Altrimenti una richiesta pendente costruita come l'approvazione degli host di oggi (`egress.py:619-724`), con lo stato `awaiting_input` accanto ad `awaiting_approval` (`plan.py:200`).
3. Risponde solo l'App, come per gli host (ADR 2026-12-12). Da CLI e MCP la richiesta resta una lacuna con causa.
4. Intanto il modello lavora su altri candidati.

Mai superabili in automatico: CAPTCHA, SMS, WebAuthn. Restano lacune.

**Elicitation MCP: per ora no, forse dopo**

- Esiste dal 2025-06-18. La modalità form non può chiedere dati sensibili: «Servers MUST NOT use form mode elicitation to request sensitive information such as passwords, API keys, access tokens».
- La modalità URL (2025-11-25) è pensata proprio per credenziali e OAuth: il valore non passa dal modello né dal client.
- Nella revisione 2026-07-28 le richieste dal server diventano risposte di tipo `InputRequiredResult` che il client soddisfa ripetendo la chiamata.
- Mukade 0.1.6 la rifiuta: si presenta come client 2025-11-25 senza dichiararla (rmcp 2.2.0). Playwright MCP non la usa.
- Può diventare il trasporto standard del canale quando Mukade la supporta; il contenuto delle richieste resta quello sopra.

**Idea non ancora valutata:** il login fatto dalla persona in una vista dal vivo del browser nel container. Passerebbe CAPTCHA, WebAuthn e la 2FA del provider senza che alcun valore passi da Daodan o dal modello.

## Richieste raccolte all’inizio

Prima dell’esplorazione Daodan può chiedere in un colpo solo le variabili mancanti e gli host previsti; i login, al primo giro, si scoprono solo esplorando. Il resto arriva durante la corsa, come descrive «Blocchi, login e input della persona».

| Richiesta | Da dove la prevede Daodan prima del run | Oggi |
| --- | --- | --- |
| Variabili d’ambiente senza valore | `variables_of` elenca per ogni comando le variabili della CI, degli esempi `.env` tracciati, dei `.env` privati usati da Compose o Dockerfile e i valori già dati (`dynamic/__init__.py:970-1135`) | In parte. La scelta dei comandi chiede già i valori prima del passo 7 (`app.py:402-428`). I segreti della CI (`${{ secrets.X }}`) e i valori calcolati vengono saltati e restano testo di una lacuna |
| Host esterni | Host dichiarati dal progetto: registri, feed, repository (`preparation/__init__.py:509-521`) | In parte. `egress.preflight` li chiede al primo passo che li usa, e «una volta» vale per l’analisi. L’esplorazione non fa preflight e chiede a corsa avviata. Gli host scritti nel codice non arrivano a `egress`. Si approvano solo le porte 443 e 80 |
| Login e credenziali | Al primo giro, da nessuna parte. Un login visto in un’analisi precedente è già scritto nel registro dell’esplorazione (`explore.cjs:546-548`), ma nessuno lo rilegge | No. Si scopre solo esplorando e diventa la lacuna `login_not_passed` |
| Consenso per effetti reali | Dal progetto: è la decisione 4 | No. Esiste solo nella spec proposta (`access-and-credentials.md:202`) |
| OTP e CAPTCHA | Mai: compaiono solo sulla pagina | No. Restano richieste durante la corsa o lacune |

- **Dove sta la schermata unica.** Dal 16 dicembre una nuova analisi esegue il passo 7 con la scelta salvata, senza mostrare prima la scelta dei comandi (`dynamic/__init__.py:111`). La schermata va come pausa prima del passo 7, come già fa `egress.wait`: le variabili si conoscono solo dopo il pre-map del passo 4.
- **Codice nuovo, senza lettori nuovi.** `egress.collect` sugli host previsti anche per l’esplorazione. `variables_of` che tiene i segreti della CI come «nome noto, valore mancante». Il login visto nell’analisi precedente che diventa una richiesta all’inizio della successiva. I valori nel keyring: oggi stanno in un JSON nella cache locale (`commands.py:375-385`).
- **Cosa resta fuori.** Le variabili lette solo nel codice: nessun passo le inventaria e non c’è ancora uno strumento ufficiale scelto. «Consenti una volta» vale per una sola analisi, come oggi, e nessun host entra in un elenco preapprovato.
- **Senza l’App** la richiesta resta una lacuna con la causa, come oggi per gli host (`mcp_service.py:368-370`).
- **Contrasto da risolvere.** La spec proposta e l’ADR 2026-11-29 chiedono le credenziali solo a fine azione (`access-and-credentials.md:142-144`): vanno emendati sul momento della richiesta.

## Segreti

Il modello vede solo nomi di segreti; un nome si digita solo sull'origine a cui è legato.

- `--secrets` di Playwright MCP prende un file dotenv: il modello passa il NOME a `browser_type` o `browser_fill_form`, Playwright digita il valore e nelle risposte rimette il nome. Microsoft lo definisce «a convenience and not a security feature».
- Per questo le maschere sono tre: quella di Playwright, quella della sessione UI (i valori e le loro forme URL e base64) e `secret_mask` di Daodan, che chiude in caso di errore.
- Nel processo del relay MCP rilegge i segreti a ogni chiamata (`coreBundle.js:67205-67221`): un segreto nuovo entra senza riavvio, quindi senza perdere ref e stato della pagina. Letto nel codice, non provato.
- Il file dotenv sta fuori dalle cartelle che `browser_file_upload` può leggere: altrimenti il testo di una pagina può indurre il modello a caricare il file dei segreti nell'app.
- Lo storage state contiene token di sessione: è anch'esso un segreto, vive solo nella cache dell'analisi e si cancella alla fine.
- Il registro delle azioni contiene solo nomi; nessuna immagine (`--image-responses omit`).

## Validazione, registro, replay, copertura

Ogni azione del modello passa da una lista chiusa di strumenti e argomenti, finisce in un registro e si può rigiocare senza modello.

**Validazione**

- Lista di strumenti ammessi, mai lista di esclusione: una nuova versione di Playwright non deve aggiungere strumenti da sola.
- Il bersaglio deve avere la forma dei ref dello snapshot corrente (`^(f\d+)?e\d+$`): altrimenti Playwright accetta qualsiasi selettore (`coreBundle.js:66784-66791`, nel 1.64.1 fissato).
- Navigazione solo verso l'origine dell'app.
- Nessun argomento `filename`: con quello snapshot, console e rete scrivono su file invece di rispondere.
- Upload solo da una cartella di file di prova.

**Registro**, una voce per azione in `explore-<n>.json`, scritta dal relay: strumento, identità del controllo (ruolo, nome e occorrenza, come `sameAs` in `explore.cjs`), argomenti con soli nomi, URL, siti di codice nell'intervallo, esito. Così `_join_control_calls` e `observed_entries` non cambiano. Un arco è `observed` solo per i recorder, mai per la parola del modello.

**Replay senza modello**: si rigiocano i locator; una divergenza è la lacuna `replay_diverged`. La traccia sta nella cache locale, mai nel file `.daodan`.

**Copertura**: gestori distinti di step 6 raggiunti negli intervalli delle azioni, meno quelli di un intervallo inattivo preso all'inizio e ogni 10 azioni. Serve perché il timer di porcupine gira in tutti gli intervalli (`benchmarks/gui-python/README.md:494-497`).

## Fatti verificati che cambiano il disegno

Sei fatti, letti alla fonte il 16 dicembre 2026, decidono la forma del disegno.

| Fatto | Conseguenza | Fonte |
| --- | --- | --- |
| `browser_evaluate` e `browser_run_code_unsafe` sono attivi di default in Playwright MCP e nessuna opzione li spegne | Playwright MCP non si dà al modello direttamente: serve il server di Daodan con la lista chiusa | `@playwright/mcp` 0.0.87 e `playwright-core` 1.64.1, `coreBundle.js:70157-70158` |
| Il `playwright-core` 1.64.1 già fissato da Daodan contiene lo stesso server MCP e la funzione `createConnection`, che `@playwright/mcp` riesporta; stesso sha256 | Nessuna dipendenza nuova per il web | tarball fissato, `coreBundle.js:75996` |
| 39 dei 44 gestori desktop raggiunti passano da `window_tk.py` | Ritirare il lettore Tk adesso perde quasi tutto il desktop | `benchmarks/gui-python/README.md:474-476` |
| Tk 9.1 (29 settembre 2026) porta l'accessibilità ma esclude il canvas | I pulsanti di CustomTkinter, disegnati su canvas, restano senza albero | tcl-lang.org, pagina di Tk 9.1 |
| I container Windows non eseguono GUI | Windows richiede una VM, che contrasta con la regola «solo il container di Daodan» | Microsoft Learn, Windows containers |
| `mukade ask remote --mcp` avvia un server MCP locale (stdio) e lo chiude a fine richiesta; il commento in `engines.py:658` riguarda solo gli harness locali | Confermato nel codice; manca la prova dal vivo su janura, che resta la prima da fare | `daodan/core/engines.py`, Mukade `mcp.rs:584-704` |

Altri due fatti pesano sui tempi: tra host e container oggi non c'è un canale bidirezionale stabile, solo `cp -` con polling o `exec`; un emulatore Android in Kiri richiede probabilmente `/dev/kvm` (non verificato).

## Mukade: che cosa regge e che cosa manca

Mukade regge il disegno sulla via `ask remote`; l'esplorazione non usa gli harness locali. Letto nel codice di Mukade 0.1.6 (`24d2665`), senza prova dal vivo.

| Bisogno | Stato | Dove |
| --- | --- | --- |
| Avviare il server MCP locale di Daodan durante un ask | sì, con `ask remote --mcp` (stdio: comando, argomenti, ambiente, cartella); chiuso a fine ask | `mcp.rs:584-704` |
| Solo gli strumenti di Daodan, niente shell né file | sì su `ask remote`; la lista chiusa la applica il server di Daodan (`--allow-tools`) | `provider.rs:470-483`, `engines.py:362-376` |
| Harness locali (Claude Code, Codex) con MCP | Mukade non blocca shell e file; su Codex `--no-tools` lascia `apply_patch`: per l'esplorazione non si usano | `codex.rs:258-301` |
| Richieste alla persona (elicitation) | no: il client dichiara 2025-11-25 senza capacità e la rifiuta; il canale resta di Daodan | `mcp.rs:568`, rmcp 2.2.0 |
| Giri di strumenti | fino a 200 (`--max-tool-rounds`); Daodan oggi passa 24, l'esplorazione ne chiede circa 40 | `ask.rs:718-725`, `engines.py:64` |
| Risposta quando si sfora giri o tempo | in 0.1.6 si perde tutto; nella 0.1.7 ([PR 33](https://github.com/acaprino/mukade/pull/33)) restano consumo, giri e chiamate, con l'errore di ciascuna | `ask.rs:1579-1623` |
| `--schema` insieme agli strumenti | sì nel codice; non testato sull'adattatore `openai-chat` degli endpoint janura | `provider.rs:470-511` |
| Binario Linux | no: release solo Windows; su Linux e Modal si compila dai sorgenti | `release.json:20-27` |

Quando Daodan passa alla 0.1.7, nella stessa modifica: estrarre anche `mukade-chat.exe` (ci si sposta `ask remote`), togliere la lettura di `result` e `output` in `tool_calls`, leggere il consumo di token anche sugli errori.

## Buchi trovati dalla revisione

Una revisione indipendente ha trovato nove buchi; i primi tre possono cambiare il disegno, gli altri lo completano.

1. **Gestore lato browser.** Risolto: il relay ospita MCP nello stesso processo e tiene i breakpoint di `explore.cjs` attorno a ogni azione (vedi «Cosa resta di explore.cjs»). Il modulo `--init-page` non serve più.
2. **Attesa della persona.** Oggi solo il proxy mette in pausa il tempo della fase. Il timeout di Mukade (900 s) e quello dell'app servita (1800 s) non si fermano. Servono una fonte di pausa per la sessione UI, un tetto d'attesa e una lacuna immediata quando non c'è l'App.
3. **Continuità tra le chiamate al modello.** Ogni ask di Mukade è effimero. Daodan oggi chiede 24 giri (`engines.py:64`), Mukade ne accetta fino a 200. Nella 0.1.6 un ask che sfora giri o timeout perde tutta la risposta, la 0.1.7 conserva consumo e chiamate. Va definito il pacchetto di ripresa tra un ask e l'altro e contati i suoi token.
4. **ZAP.** Risolto: il proxy resta del browser di Daodan e il relay conserva il conteggio degli scambi, con `Network.enable` su ogni pagina aperta (vedi «Cosa resta di explore.cjs»).
5. **Browser e proxy.** Risolto: MCP non lancia un browser, riceve quello fissato che Daodan apre con il proxy di ZAP.
6. **Webview.** Playwright MCP non avvia Electron né Tauri: serve un percorso o una lacuna dichiarata.
7. **Casi di accesso non coperti.** OAuth verso un provider esterno, TOTP, codice o link per email, HTTP Basic, permessi del browser, file da caricare, finestre e schede nuove, dialoghi modali (68 pressioni su 165 fallite su un dialogo modale).
8. **Guasti.** Browser chiuso per memoria, app che si chiude, sessione `exec` che cade, analisi concorrenti che condividono le richieste pendenti.
9. **Regole del repository.** Un test sul confine host per ogni nuovo processo lanciato sull'host; CPU e memoria dichiarate per il nuovo osservatore; la copertura di sicurezza delle dipendenze per ogni server MCP nuovo.

## Contrasti con ADR e spec

La tua direzione (l'AI guida l'esplorazione e si chiede alla persona durante il lavoro) contraddice tre documenti proposti; vanno sostituiti o emendati con un ADR nuovo.

| Documento | Che cosa dice oggi | Che cosa cambia |
| --- | --- | --- |
| ADR 2026-12-09, esplorare prima col codice e far agire il modello solo sulle lacune | Passo 1 programmatico sempre; il modello agisce solo dopo, con 6 azioni chiuse, 12.000 caratteri di albero e 8 turni per lacuna; rifiuta un esploratore guidato dal modello dall'inizio | Con un motore il modello guida dall'inizio, dopo la misura |
| ADR 2026-11-29, superare gli accessi prima con la via del progetto | Rifiuta la pausa a metà corsa per chiedere credenziali | Si chiede durante l'esplorazione, ma solo per i valori digitati nei form |
| Spec `access-and-credentials.md` | Richiesta solo a fine azione; tabella dei passi; schema dei turni | Si allinea ai due ADR nuovi |
| `docs/reference/configuration.md` | Nulla chiede credenziali durante l'esecuzione | Si aggiorna |
| `docs/architecture/services/desktop-windows.md` e step 07 | `explore.cjs` e `pressWindow` sono il pilota | Si aggiornano dopo la misura |

L'ADR 2026-12-12 (risponde solo l'App per gli host) non si contraddice: si estende agli input che non riguardano la rete.

## Decisioni per Alfio

**Sul server universale**

- **`ui_coverage` al modello.** Proposta: no, confluisce in `ui_goals`, perché nelle prove il braccio M ha passato al modello i segnali dell’oracolo.
- **Funzioni specifiche della piattaforma.** Proposta: solo come verbi di Daodan, aggiunti quando servono su almeno due progetti; mai gli strumenti dell’adattatore passati così come sono.
- **Windows.** Un adattatore in una VM Windows contrasta con la regola che il codice del progetto gira solo nel container di Daodan, e Windows-MCP preme per coordinate. Da scegliere: la VM diventa un ambiente isolato di Daodan a pieno titolo, oppure Windows aspetta.
- **Mobile.** Appium MCP (il suo agente UI è sperimentale) o mobile-mcp: da scegliere quando si arriva al mobile.

Quattro scelte sono tue; per ciascuna c'è una raccomandazione.

1. **Senza un motore configurato, che cosa resta dell'esplorazione?**
   - Opzioni: tenere `explore.cjs` congelato come ripiego permanente; ritirarlo dopo la misura, con la lacuna `ui_exploration_needs_engine` e il replay delle tracce locali; ritirarlo subito.
   - Raccomandato: ritirarlo dopo la misura. Rispetta «non mantenere esploratori», ma non toglie l'esplorazione a chi non ha un motore prima di aver provato che il modello fa meglio.
2. **Credenziali e input dei form durante l'esplorazione?**
   - Opzioni: emendare l'ADR 2026-11-29 solo per i valori digitati nei form, con i valori nel keyring; lo stesso, con i valori nella cache `env_values`; restare alla richiesta a fine azione.
   - Raccomandato: emendare, con il keyring. `env_values` è un JSON in chiaro (`commands.py:375-385`); le variabili lette all'avvio di un processo restano a fine azione.
3. **Toolkit desktop senza albero (tkinter, CustomTkinter, Dear PyGui, PyQt5 da wheel)?** Sostituisce la scheda di decisione aperta prima.
   - Opzioni: lacuna `window_not_explored` e `window_tk.py` congelato finché l'albero di Tk 9.1 non è misurato in Kiri; visione con clic a coordinate se passa una regola su almeno 2 casi; lettori dentro il processo dell'app (sitecustomize, `KIVY_HOME/mods`, `sys.remote_exec`).
   - Raccomandato: lacuna più lettore Tk congelato. Tk dà 39 dei 44 gestori raggiunti; la regola di `benchmarks/gui-atspi` vieta le pressioni su un punto dello schermo; i lettori dentro il processo sono codice per libreria.
4. **Azioni del modello con effetti su servizi remoti reali?**
   - Opzioni: solo account di prova con un avviso fisso; solo account di prova più un consenso per progetto per le azioni distruttive o esterne, altrimenti lacuna `destructive_skipped`; solo lettura sugli host remoti approvati.
   - Raccomandato: account di prova più consenso per progetto. Il proxy non vede i metodi dentro TLS e l'effetto di un'azione lo dichiara il modello: la macchina non può fermare una scrittura da sola.

## Prima misura e regole scritte prima

Si parte da una prova quasi gratis che decide se il disegno sta in piedi, poi si confronta il modello con l'esploratore di oggi.

**Passo 0, senza modello e senza Modal**

- Prova dal vivo di `mukade ask remote --mcp` con il server MCP di Daodan su `janura-fast`: 40 giri e `--schema` su openai-chat. Gira su Modal con Mukade compilato lì, perché oggi Mukade non pubblica un binario Linux. Il tentativo nelle prove di ui-probe è rimasto inconcludente: timeout del gateway Janura e limiti di spesa di Modal.
- Il canale tra fronte, sessione e relay regge? Regola R0: resta `exec -i` se la mediana andata e ritorno è al massimo 500 ms con 0 perdite; altrimenti `cp -` con polling, soglia 1 s. Sul trasporto è già passata nelle prove di ui-probe (600 eco su 600, mediana circa 0,1 ms, righe JSON); manca la misura con messaggi MCP e dall’host Windows attraverso `wsl.exe`.

**Corpus**

- Web: le 4 app esplorate l'11 dicembre (healthchecks, saaskit-deno, qwik-city-movies, flower) più convertx, l'unica dove si prova il login per registrazione.
- Desktop: 4 finestre della corsa 49795830086 (porcupine e ctk-theme-builder via Tk, normcap e suncal via AT-SPI).
- Stessi commit fissati.

**Bracci**: P, l'esploratore di oggi; M, il modello (`janura-bench`, al massimo 40 azioni per app, 3 corse); R, il replay di ogni traccia di M.

**Da fare prima di fissare le regole**

- Ricalcolare P con la stessa metrica di M dai risultati salvati: oggi 43 gestori desktop includono il timer di porcupine, e lo 0 web conta pressioni con gestore, non gestori raggiunti. I numeri non sono confrontabili.
- Decidere se sul web si contano solo i siti del server o si aggiunge il lettore lato browser (buco 1).

**Regole, una per superficie**

- R1 web e R1 desktop, separate: M diventa il default con un motore se raggiunge almeno 1,5 volte i gestori di P, almeno 2 app di 2 stack diversi raggiungono un gestore che P non ha mai raggiunto, 0 fallimenti di maschera, ogni app entro 900 s. Se non passa, l'ADR 2026-12-09 resta com'è per quella superficie.
- R2: il replay resta se nell'80% delle app ogni replay raggiunge almeno il 90% dei gestori di M.
- R3: una corsa che supera 2 milioni di token in ingresso si ferma e conta come fallita.
- La regola vale per la classe di modello misurata, non per ogni motore.

**Costo**: Modal avviato a mano, circa 9 app per 13 corse (1 P, 3 M, 9 R), cioè circa 117 corse-app. Token non stimati in modo affidabile: ordine di 10 milioni in ingresso, da misurare. La prova resta in `benchmarks/` come test che si riesegue.

## Fonti

Pagine e file letti il 16 dicembre 2026; i percorsi senza dominio sono del repository Daodan, ramo `claude/project-thread-8m7ku5`.

- [Playwright MCP, README](https://github.com/microsoft/playwright-mcp/blob/main/README.md) e [LICENSE](https://github.com/microsoft/playwright-mcp/blob/main/LICENSE) (Apache-2.0); [versioni su npm](https://registry.npmjs.org/@playwright/mcp)
- [MCP, elicitation, revisione 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation) e [versioni della specifica](https://modelcontextprotocol.io/specification/versioning)
- [chrome-devtools-mcp, strumenti](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md)
- [Tcl/Tk 9.1](https://www.tcl-lang.org/software/tcltk/9.1.html)
- [Windows containers e GUI](https://learn.microsoft.com/en-us/virtualization/windowscontainers/quick-start/lift-shift-to-containers)
- [libatspi](https://docs.gtk.org/atspi2/), [UI Automator](https://developer.android.com/training/testing/other-components/ui-automator), [appium-mcp](https://github.com/appium/appium-mcp/blob/main/README.md), [mobile-mcp](https://github.com/mobile-next/mobile-mcp/blob/main/README.md), [Windows-MCP](https://github.com/CursorTouch/Windows-MCP/blob/main/README.md)
- [Mukade](https://github.com/acaprino/mukade), codice 0.1.6 (`24d2665`), e la [PR 33](https://github.com/acaprino/mukade/pull/33) per la 0.1.7
- Repository: `daodan/core/entries.py`, `daodan/core/engines.py`, `daodan/core/dynamic/explore.cjs`, `daodan/core/dynamic/app.py`, `daodan/core/container.py`, `daodan/core/egress.py`, `benchmarks/gui-python/README.md`, `benchmarks/ui-flows-auth/README.md`, `docs/adr/`, `docs/specs/proposed/access-and-credentials.md`
