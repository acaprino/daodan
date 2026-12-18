# Esplorazione delle UI guidata dall'AI: proposta e punti aperti

Proposta aggiornata il **17 dicembre 2026** · [Base della proposta dopo la PR 72](https://github.com/acaprino/daodan/commit/e21ede8dac6d31888b02f5c04988b150923fee60) · [Prove degli adattatori](../../benchmarks/ui-vision/agent.md) · [Roadmap generale](../roadmap.md)

## In breve

**Daodan avvia l’app. L’adattatore legge la prima schermata e prova a navigare con il proprio script. L’AI interviene se serve.** A ogni azione Daodan verifica il bersaglio, osserva l’effetto e conserva le prove disponibili.

**L’AI è quella configurata in Daodan.** Ogni richiesta, anche per leggere uno screenshot, passa esclusivamente da Mukade verso l’harness locale o l’API selezionata. L’esplorazione usa la stessa configurazione del resto di Daodan. Non sceglie un secondo modello per la visione.

Immagina che Playwright prema «Salva» in una pagina web e si apra un dialogo nativo. Daodan sospende i comandi della pagina, verifica chi sa leggere il dialogo e offre solo le azioni possibili lì. Se può ottenere soltanto un’immagine sicura, può chiedere al modello di interpretarla. Per premere un punto serve un’autorizzazione distinta. Se manca un modo sicuro di proseguire, resta una lacuna con la causa.

Oggi Daodan ha l’esplorazione scritta e i lettori desktop. Daodan usa [Mukade 0.1.8](https://github.com/acaprino/mukade/releases/tag/v0.1.8), che supporta gli screenshot MCP su `ask remote`. Nel prodotto l’invio delle immagini resta disattivato. Il contratto qui sotto è una **proposta**.

| Dove | Cosa funziona oggi |
| --- | --- |
| [Passo 7 ordinario](../architecture/steps/07-run-and-observe.md#active-surfaces) | Daodan esplora le pagine e può leggere la scheda dopo l’invio di un form. Sul desktop Linux usa Tk e AT-SPI. La guida tramite modello rimane disattivata. |
| [Sessione testuale](../../benchmarks/ui-vision/session.md) | Lo script invia il form. Il modello propone un pulsante per volta nella stessa scheda e Playwright verifica ogni clic. |
| [Agente MCP diretto](../../benchmarks/ui-vision/agent.md#live-results) | Su GUI sintetiche il modello sceglie fra riferimento e immagine. Lo stesso prompt ha funzionato su Chromium, Tkinter e GTK 3. |
| [Gesti nativi in Kiri](../../benchmarks/ui-vision/step7.md) | Con Mukade e risposte simulate, Daodan ha collegato tre clic su Chromium e tre su Tkinter alle rispettive funzioni Python. |

Su [ConvertX in Kiri](../../benchmarks/ui-vision/convertx.md#one-session-two-authors) il pianificatore locale
ha raggiunto quattro funzioni del browser senza IA, come le prove con Mukade. La sola
configurazione iniziale ne ha raggiunta una. In una sola sessione ibrida il pianificatore ha prestato
la sessione al modello una volta, per il ritaglio, e ha raggiunto le stesse quattro con metà delle chiamate.
Con il preload sperimentale di Bun ogni gesto riporta anche i siti eseguiti dal server: aprire History
non esegue funzioni del browser ma dieci siti del server.

### Stato al 17 dicembre 2026

| Stato | Cosa |
| --- | --- |
| **Operativo nel prodotto** | Passo 7 con lo script di `explore.cjs`, guida AI spenta. Il gesto guidato ora riceve anche i siti del server dell’intervallo, l’idle si rilegge su ogni pagina nuova e un intervallo completo senza chiamate è vuoto, non mancante. |
| **Sperimentale, nel benchmark** | [Sessione](../../benchmarks/ui-vision/ui_agent.py) con memoria, frontiera e prestito al modello (`explore(advisor)`), [memoria](../../benchmarks/ui-vision/ui_memory.py) con chiusura del registro e intervalli a tre stati, collegamento ai punti di ingresso del passo 6 con `link_types.join`, preload Bun per i siti del server, relay che tiene la chiave fuori dalla VM del progetto ([`modal_kiri.py`](../../benchmarks/ui-vision/modal_kiri.py)). |
| **Da misurare** | Sessione ibrida su `janura-fast` (il gateway interno non rispondeva da Modal; su `openrouter-sonnet` il 18 dicembre i tre bracci live sono confermati e l’ibrido ha usato 3 chiamate, [ConvertX](../../benchmarks/ui-vision/convertx.md#one-session-two-authors)), progetti reali oltre ConvertX con i passi 1–6, desktop ibrido (Tk, GTK, Qt), soglie di somiglianza su casi reali, sottrazione dell’attività di fondo lato server. |
| **Futuro** | Integrazione nel passo 7 dopo la misura su più progetti, con la guida AI spenta per default; lettori Windows UI Automation e pywinauto; replay di operazioni con effetti solo con autorizzazione esplicita. |

### L0 · Cosa prendiamo dagli altri agenti

**[Guida del modulo Agente UI](../architecture/services/ui-agent/README.md)** · Segui un clic nel codice e leggi l’esito della sessione.

Da Alumnium prendiamo obiettivi e pianificazione, da Midscene la continuità della sessione,
da Agent TARS l’alternanza fra strumenti nativi e visivi e da FlowState la memoria con grafo degli stati,
famiglie di controlli e frontiera autonoma. Playwright legge e aziona le pagine web.
Daodan aggiunge la correlazione con il codice eseguito,
la misura separata di novità della GUI e novità del codice e la verifica della copertura.
Abbiamo [provato Midscene](../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers)
su schermate simulate. Il [ciclo MCP diretto](../../benchmarks/ui-vision/agent.md) ha superato
nove prove offline. Dopo tre tentativi respinti dal controllo del protocollo, Sonnet tramite
Mukade ha completato cinque prove con il prompt aggiornato. In due di queste ha trovato
«Salva» disegnato accanto ad «Annulla» nativo.

[L1 · Visione d’insieme](esplorazione-ui-guidata-dall-ai/intake.md) →
[L2 · Scelte per progetto](esplorazione-ui-guidata-dall-ai/intake.md#l2--scelte-per-progetto) →
[L3 · Memoria e grafo degli stati](esplorazione-ui-guidata-dall-ai/memoria-e-stati.md) →
[L3 · Prompt e azioni](esplorazione-ui-guidata-dall-ai/turno-guidato.md) →
[L4 · Sorgenti, licenze e prove](../research/prompt-ui-tools.md)

## Architettura

```mermaid
flowchart TD
  D["1 · Daodan, passo 7<br/>avvia il comando scelto in Kiri"] --> W["2 · Pagina o finestra pronta"]
  W --> A["3 · Adattatore<br/>verifica, legge e propone il prossimo passo"]
  A --> S["4 · Sessione UI di Daodan<br/>stato, regole, maschere, budget e registro"]
  S -->|script, replay o proposta del modello| V["Verifica una sola azione"]
  S -->|lacuna affrontabile e motore configurato| M["Mukade"]
  M <-->|scelta di Daodan| AI["Harness locale o API configurata"]
  M <-->|client MCP della configurazione scelta| F["Server MCP Python di Daodan"]
  F <-->|strumenti ui_* autorizzati| S
  S <-->|richieste alla persona| P["App di Daodan"]
  V -->|ammessa| E["Adattatore in Kiri<br/>esegue una sola volta"]
  V -->|rifiutata| S
  E --> A
  E -.-> R["Recorder disponibili"]
  R -.-> S
  S -->|fine o limite| G["Risultati verificati e lacune"]
```

Il [passo 7](../architecture/steps/07-run-and-observe.md) rispetta la selezione locale. Con `run_commands=none` o una scelta vuota non avvia nulla. Nel disegno proposto la sessione vive sull’host, separata per ogni app e avvio. Il fronte MCP dura una domanda di Mukade. Chiuderlo lascia vivi la sessione, il browser e gli eventuali dialoghi. Il progetto e i driver girano nel [container di Daodan](../adr/2026-12-11-run-project-code-only-in-daodans-container.md). La chiave del modello resta fuori.

## Dal benchmark al passo 7

**Quale funzione dell’app è stata eseguita in risposta al clic?** Il [primo confronto in Kiri](../../benchmarks/ui-vision/step7.md)
ha verificato i primi tre passaggi su due GUI sintetiche. Nelle prove visive e su GTK resta
la verifica degli eventi della GUI. L’esplorazione ordinaria continua a usare lo script.

| Passaggio | Cosa conservare | Prova di riuscita |
| --- | --- | --- |
| 1 · Consegnare la GUI aperta | Sul web [`pilot.onArrival`](../../daodan/core/dynamic/explore.cjs) riceve la scheda corrente. Sul desktop [`app.cjs`](../../daodan/core/dynamic/app.cjs) registra l’avvio e salva la prima lettura. | Un solo invio del form, nessuna visita di controllo. Sul desktop restano la marca di avvio e `window-<n>.json`. |
| 2 · Misurare un gesto nativo | Riutilizzare i riferimenti di Playwright o dare a `pressWindow` il solo controllo selezionato. Aprire e chiudere un intervallo distinto per gesto. | Un clic produce un solo evento. Le chiamate successive rimangono separate da quelle del form o dell’avvio. Una risposta persa ferma la sequenza. |
| 3 · Collegare le prove | [`app.py`](../../daodan/core/dynamic/app.py) convalida `explore-<n>.json`. Solo l’host calcola `joined` e `handler_id`. | Confrontare con il giro scritto. Una conferma visibile senza dati sufficienti del recorder conserva la lacuna di attribuzione. |
| 4 · Valutare la visione | Provare separatamente i permessi di cattura, invio e clic. Prima della trasmissione identificare l’area ammessa e proteggere i pixel. | Nessun pixel privato in uscita. Se cambiano contenuto, fuoco o bersaglio, nessun clic. |

Il prossimo confronto richiede una prova su applicazioni reali, con lo stesso stato iniziale
per lo script e per la sessione guidata. Restano valide le [soglie sul corpus](#prima-misura-e-regole-scritte-prima)
prima di cambiare il comportamento predefinito.

## Contratto degli adattatori UI

### Tre disegni indipendenti

La PR 72 confrontava tre architetture dell’esploratore (minima, controllo, copertura) e privilegiava il controllo nella sessione. Qui si valuta una scelta più specifica. Che cosa deve fornire un adattatore perché la stessa sessione possa guidare interfacce diverse?

**A · Un server nativo per avvio.** Il launcher sceglie un server, per esempio Playwright MCP. Una facciata traduce le chiamate autorizzate e salva i riferimenti e i comandi del server. Ogni server si occupa di leggere, agire e ritrovare i bersagli. Il percorso termina se il server perde accesso alla UI.

**B · Un albero comune.** Ogni lettore produce nodi con ruolo, nome, stato, relazioni e azioni. Un pilota centrale decide come navigare e rigioca le azioni su percorsi dell’albero. Il lettore risolve il nodo nel widget reale. Dove l’albero manca o la conversione perde l’identità, l’azione si ferma.

**C · Una sessione, capacità per finestra.** La sessione chiede ai driver che cosa possono osservare e fare sul bersaglio attuale. Il driver tiene i riferimenti nativi e può proporre la prossima mossa con il proprio script. La sessione sceglie un esecutore per azione e registra l’effetto. Al cambio di bersaglio rinnova la lettura. Una finestra può offrire anche la sola osservazione.

### Giudizio e sintesi

| Criterio | A · Server per avvio | B · Albero comune | C · Capacità per finestra |
| --- | --- | --- | --- |
| Riutilizzo di Playwright | Diretto, con lo schema nativo | Richiede conversione e risoluzione inversa | Diretto dietro pochi verbi |
| Pagina → dialogo nativo → pagina | Si ferma al dialogo | Funziona se entrambi producono nodi | Cambia lettore e conserva lo stato |
| Canvas senza controlli accessibili | Dipende dal server scelto | L’albero resta vuoto | Immagine facoltativa, anche senza input |
| Autorizzazione e segreti | Da verificare per ogni server | Un filtro sui nodi comuni | Un filtro nella sessione e verifica locale prima dell’invio |
| Replay da un nuovo avvio | Dipende dai locator del server | Percorso comune, fragile se cambia l’albero | Identità nativa e riscontro dell’effetto per passo |
| Costo principale | Estendere ogni integrazione | Mantenere lo schema per tutti i toolkit | Gestire cambi di finestra e riferimenti scaduti |

**Scelta proposta · C.** Da A prendiamo il riuso delle API native, da B il piccolo insieme di comandi controllati. È decisivo poter cambiare lettore conservando lo stato dell’app e rivalutando i permessi sulla nuova finestra, anche quando manca un albero. Il costo in più va misurato su finestre miste.

### Chi fa cosa

| Parte | Responsabilità |
| --- | --- |
| Launcher del passo 7 | Avvia e arresta l’app, fornisce l’identità dell’avvio e il perimetro consentito, prepara schermo privato, browser e recorder disponibili. |
| Sessione UI | Possiede i bersagli autorizzati, sceglie il driver, valida ogni mossa, applica limiti e maschere, tiene il registro, gestisce richieste e replay. Funziona anche senza MCP e senza modello. |
| Adattatore in ambiente isolato | Interroga lo strumento nativo, conserva i riferimenti reali, propone passi automatici, esegue un comando ammesso e riporta quanto osservato. Può usare una libreria, uno script già esistente o un server MCP. |
| Fronte MCP Python | Traduce solo i verbi `ui_*` della singola sessione. Nessuna decisione di sicurezza dipende dal prompt. |
| Recorder e validazione delle prove | I recorder raccolgono gli eventi nel container. L’host valida i dati e collega al grafo solo le prove compatibili. |

### Interfaccia interna

Sono operazioni logiche fra sessione e adattatore. Restano private anche quando il trasporto usa MCP. Il bersaglio è una pagina, finestra, area incorporata o finestra modale individuata a partire dall’avvio. Il modello non sceglie PID, handle, porte, driver o percorsi.

| Operazione | Ingresso → uscita | Vincolo |
| --- | --- | --- |
| `probe` | Avvio e bersaglio → capacità effettive e cause dei limiti | Sola lettura. Verificare a parte lettura strutturata, immagine, azioni per controllo e input a coordinate. La presenza di un pacchetto o di una finestra non basta. |
| `attach` | Bersaglio verificato → collegamento privato al driver | Riusa la finestra o il contesto già aperto. Prepara la strumentazione prima della prima azione. |
| `observe` | Collegamento → vista nativa, riferimenti, azioni possibili, blocchi | Può proporre il prossimo passo dello script. Anche la prima osservazione passa da qui. Nessuna navigazione implicita. |
| `act` | Vista corrente e un comando convalidato → esito, eventuali prove private | Ricontrollo locale, una sola esecuzione fra le marche disponibili, poi nuova osservazione. |
| `close` | Collegamento → risorse rilasciate | Ripetibile anche dopo errore, annullamento o timeout. Revoca riferimenti e canale, chiude le risorse del driver. Il launcher chiude l’app. |

La sessione può usare più lettori nello stesso avvio. Per ciascun controllo preferisce l’API che ne dimostra identità e azione. Se due lettori descrivono «Salva», non ne deduce che sia lo stesso pulsante. Tiene separati i riferimenti e sceglie un solo esecutore. Se il bersaglio resta ambiguo, si ferma. Una modale sospende la finestra sottostante. Alla chiusura si osserva di nuovo la finestra di ritorno.

Il passaggio a un altro driver è ammesso prima dell’invio o durante una nuova osservazione. Il launcher deve poter ricondurre anche le nuove finestre all’avvio autorizzato. Se nessun lettore risponde, si conserva la causa di ciascun tentativo. Il passo 7 la traduce nelle lacune previste, per esempio `window_not_explored` sul desktop.

### Cosa vede il modello

Questa sezione illustra la proposta estesa. Il [contratto già provato](../architecture/services/ui-agent/contratto-mcp.md#esempio-di-scambio)
usa `heading`, `message`, `buttons` e una lista `actions`. Il lettore scelto resta interno.

La sessione prepara una vista limitata e mascherata. `snapshot_id` è opaco e identifica una sola lettura. Internamente lega analisi, avvio, bersaglio, lettori e tabella dei riferimenti. L’identità del driver è esterna al dato nativo. Il testo della UI rimane un dato non fidato, anche quando sembra impartire istruzioni.

Ogni risposta a una mossa distingue `status` (esito della mossa), `blocked` (eventuale causa che impedisce di proseguire) e la nuova vista, se leggibile. La vista contiene `snapshot_id`, `adapter`, `view` e `actions`. Le azioni per controllo sono associate al riferimento, quelle generali alla vista. In assenza di albero `view` può contenere la sola indicazione della disponibilità di un’immagine. Le cause sono brevi e mascherate. Nessun errore restituisce il messaggio grezzo del driver.

Ecco una vista web, una richiesta e la risposta nella stessa pagina, senza recorder. Gli identificativi sono di esempio.

```json
{
  "snapshot_id": "s7",
  "adapter": "playwright",
  "view": "- button \"Salva\" [ref=r4]",
  "actions": { "r4": ["ui_click"] }
}
```

```json
{ "tool": "ui_click", "arguments": { "snapshot_id": "s7", "ref": "r4" } }
```

```json
{
  "status": "executed",
  "snapshot_id": "s8",
  "adapter": "playwright",
  "view": "- status \"Salvato\"",
  "actions": {}
}
```

`executed` indica che il driver ha eseguito il comando. «Salvato» è un effetto visibile. Per attestare il salvataggio nel database o identificare un gestore servono prove proprie. Una seconda chiamata con `s7` viene rifiutata, anche se la pagina torna identica.

### Strumenti MCP proposti

Nel [benchmark](../../benchmarks/ui-vision/ui_agent.py) sono disponibili quattro strumenti.
`ui_snapshot` restituisce una sola volta la lettura iniziale. `ui_click`, `ui_screenshot` e
`ui_click_point` restituiscono la nuova vista quando riescono. Un riferimento scaduto ferma
la sessione. Il rinnovo dopo `stale` e gli altri verbi nella tabella sono estensioni proposte.

A ogni domanda il fronte registra solo l’intersezione fra lista autorizzata e capacità disponibili, comprese le operazioni di sessione. La vista restringe ulteriormente le azioni per bersaglio. Ogni chiamata viene ricontrollata. Se nella nuova finestra serve un verbo assente, la sessione riapre il fronte alla prossima domanda. Una lista assente o vuota in modalità UI chiude l’accesso.

| Verbo | Argomenti oltre a `snapshot_id` | Esecuzione ammessa |
| --- | --- | --- |
| `ui_snapshot` | Nessuno, senza ID di vista | Legge lo stato corrente con `browser_snapshot` o il lettore della finestra. Rinnova i riferimenti anche dopo `stale`. |
| `ui_click` | `ref` | `browser_click` o azione nativa del lettore che ha emesso il riferimento |
| `ui_fill` | `ref` e uno fra testo di prova e nome del segreto | `browser_fill_form` per un campo o equivalente verificato, con vincolo sul destinatario |
| `ui_select` | `ref` e opzione offerta | `browser_select_option` per un select nativo o equivalente |
| `ui_navigate`, `ui_back` | Destinazione ammessa per il primo | `browser_navigate`, `browser_navigate_back`, solo sulla stessa origine dell’app. Verificare anche la destinazione di ogni redirect prima di seguirlo. |
| `ui_key`, `ui_dialog` | Tasto ammesso o risposta offerta al dialogo corrente | `browser_press_key`, `browser_handle_dialog` o equivalente, con controllo del fuoco |
| `ui_upload` | ID di un file di prova e riferimento al dialogo di upload attivo | `browser_file_upload` con file predisposto da Daodan |
| `ui_screenshot` | Solo la vista corrente | Immagine limitata al bersaglio e mascherata, se autorizzata e trasportabile |
| `ui_click_point` | ID immagine e punto relativo all’immagine | Solo sperimentale, disabilitato di default. Richiede un controllo distinto dall’autorizzazione alla cattura. |
| `ui_need` | Tipo, nomi o riferimenti pertinenti e motivo breve | La sessione apre una richiesta ammessa e restituisce solo lo stato. |
| `ui_goals` | Cursore facoltativo, senza ID di vista | Obiettivi rimasti e spunte verificate. Gli eventi di rete, le chiamate e i segnali del benchmark restano privati. |

I verbi specifici entrano dopo una necessità misurata su almeno due progetti. Nessun inoltro generico verso Playwright, shell, file system o registro di Windows. Si costruiscono gli argomenti da zero secondo lo schema chiuso. Si rifiutano anche selettori arbitrari, `_meta`, `filename` e campi extra.

### Validità di un’azione

1. **Prima dell’invio** la sessione verifica origine della proposta, autorizzazioni, budget, vista e appartenenza del riferimento alla lista delle azioni. Il driver riconferma identità, stato attivo, visibilità, fuoco dove richiesto e assenza di una modale che intercetta l’azione. Un riferimento scaduto o ambiguo dà `stale`, una violazione dà `denied`. Nessuna pressione.
2. **All’invio** la sessione consuma la vista e serializza i comandi, anche se il client ne presenta due insieme. Il driver delimita l’intervallo dei recorder disponibili ed esegue una volta. Un errore sicuramente precedente all’effetto dà `failed`. Se dopo l’invio si perde la risposta, l’esito è `unknown`. Vietato ritentare automaticamente, anche cambiando driver o riaprendo Mukade.
3. **Dopo l’invio** il driver chiude l’intervallo anche su errore, attende entro un limite e osserva lo stato raggiunto sul posto. L’esito dell’azione resta separato da eventuali errori di lettura o registrazione. Con `unknown` si tenta di accertare l’effetto in sola lettura. Se resta incerto, la sequenza termina con la causa.
4. **A ogni nuova lettura**, cambio di bersaglio, pausa, perdita del canale o fine sessione scadono i vecchi riferimenti. Se un clic apre una modale, il clic resta `executed` e `blocked` spiega il vincolo sulla pagina sottostante. Se l’app si chiude si conserva l’ultimo esito noto, senza inventare la vista successiva.

### Immagini e input a coordinate

Il driver può proporre una cattura già alla prima osservazione, anche quando l’albero è vuoto. **Tesseract è escluso dall’adattatore e dalle prove.** Il modello configurato interpreta i pixel tramite Mukade, senza un passaggio OCR separato. I lettori nativi continuano a fornire i dati strutturati disponibili. La sessione distingue tre permessi indipendenti.

| Capacità | Condizioni minime | Se manca |
| --- | --- | --- |
| Catturare | Schermo isolato, area dell’app identificabile, nessuna finestra estranea sovrapposta. Cattura limitata al bersaglio. | Sola lettura strutturata se disponibile |
| Mostrare al modello | Mascherare i pixel e rimuovere i metadati privati prima dell’uscita. Servono consenso e supporto verificato per immagini e strumenti sulla configurazione scelta in Daodan. | Si scarta l’immagine. Nessun dato immagine nei campi di testo e nessun cambio di motore. |
| Premere un punto | Esperimento autorizzato, immagine corrente, posizione interna al ritaglio, stessa finestra, scala DPI, geometria, fuoco e contenuto riconfermati subito prima dell’azione. | Nuova osservazione o lacuna. Nessun clic alla cieca. |

`ui_screenshot` rinnova la vista e associa a quella lettura `image_id`, larghezza e altezza del ritaglio in pixel. `ui_click_point` richiede entrambi gli ID e un punto `(x, y)` misurato dall’angolo superiore sinistro dell’immagine. La trasformazione in coordinate dello schermo resta al driver. Se la cattura fallisce o viene trattenuta, non si emette alcun `image_id`.

Nel percorso visivo sono esclusi inserimento di segreti, effetti esterni e azioni distruttive o di effetto incerto. Un punto da solo non identifica un controllo e non è rigiocabile. Immagini, coordinate e handle non entrano nella traccia persistente. Oggi [gui-atspi](../../benchmarks/gui-atspi/README.md) esclude il clic a coordinate. Serve una prova separata con regola preventiva su almeno due casi e una decisione esplicita prima di abilitarlo.

## Il ponte su ogni piattaforma

| Bersaglio | Strumento da riusare o valutare | Limite attuale |
| --- | --- | --- |
| Web | [API Playwright](../../daodan/core/dynamic/ui_buttons.cjs) sulla scheda di `explore.cjs`. Il server MCP della prova è di Daodan. | Riuso della stessa scheda verificato su pagina sintetica. L’eventuale server Playwright MCP sullo stesso contesto resta da provare. |
| Tk e ttk | [Lettore Tk](../../daodan/core/dynamic/window_tk.py) con `send` e `invoke` | I pulsanti disegnati possono sfuggire alla lettura. Il [caso misto](../../benchmarks/ui-vision/agent.md#live-results) ha alternato lettura nativa, immagine e di nuovo lettura nativa. |
| Qt, GTK e altri toolkit Linux | [Lettore AT-SPI](../../daodan/core/dynamic/window_reader.py) se l’app pubblica controlli utilizzabili. Valutare le API ufficiali del toolkit per le lacune misurate. | Nel [corpus desktop](../../benchmarks/gui-python/README.md) 39 dei 44 gestori raggiunti passano da Tk. PyQt5 da wheel e Dear PyGui sono fra i casi senza albero utilizzabile. |
| UI solo grafica | La [finestra sintetica](../../benchmarks/ui-vision/agent_desktop.cjs) usa `ComputerDevice` di Midscene. La [prova su Dear PyGui](../../benchmarks/ui-vision/window-vision.md) usa XTEST e X RECORD sullo schermo privato di Kiri. Il modello interpreta l’immagine tramite Mukade. | Su Dear PyGui, [due clic consecutivi](../../benchmarks/ui-vision/window-sequence.md) con due ritagli autorizzati e una nuova funzione Python. Da misurare la scelta tra percorsi diversi. |
| Windows, compresi `.exe` generici | Valutare UI Automation e Win32, anche tramite i due backend di pywinauto, per ciascuna finestra. Eventuale percorso visivo con gli stessi vincoli. | L’estensione non rivela il toolkit. Occorre un ambiente GUI isolato ammesso. Una VM Windows richiede una decisione del proprietario. Escluso il desktop dell’utente. |
| Android | Valutare UI Automator tramite Appium o un ponte mobile mantenuto | Da verificare isolamento, emulatore, accesso a KVM e supporto agli input. |

Un programma senza sorgenti né recorder può, in prospettiva, lasciare un percorso di schermate e azioni verificabili. Questo richiede un launcher autorizzato e un driver utilizzabile. Nel desktop attuale le pressioni dipendono dal recorder. Il contratto separa la capacità di navigare dalla capacità di associare una pressione al codice.

## Cosa resta di explore.cjs

Il [percorso misurato](../../benchmarks/ui-vision/session.cjs) richiama `explore` come libreria.
Passa la scheda già aperta al lettore Playwright e pubblica gli strumenti `ui_*` tramite il
[server MCP Python di Daodan](../../benchmarks/ui-vision/agent_mcp.py). Il percorso seguente
valuta separatamente il server MCP di Playwright.

Prima scelta per il web da provare in Kiri. Un relay Node per avvio usa [`explore.cjs`](../../daodan/core/dynamic/explore.cjs) come libreria e ospita il server già incluso in `playwright-core` 1.64.1. `tools.createConnection(config, contextGetter)` riceve il contesto preparato da Daodan con `browser.isolated: false`. Un secondo contesto richiesto a `SimpleBrowser` fallisce. Per questa strada bastano le dipendenze esistenti. L’accesso interno a `lib/coreBundle` richiede una voce in [upstream-gaps](../upstream-gaps.md) e una prova legata a `app.PLAYWRIGHT` all’implementazione.

| Cosa fa Playwright | Cosa conserva Daodan | Cosa dimostrare sullo stesso browser |
| --- | --- | --- |
| Navigazione, form, click, dialoghi e snapshot | Avvio di `chrome-headless-shell` 1248 fissato, contesto e pagina correnti, limiti e file di prova | Un solo contesto e la stessa pagina fino a una navigazione o apertura esplicita. `browser_snapshot` esplicito per i riferimenti. |
| Esecuzione del gesto | Breakpoint CDP su `click` e `submit`, esclusione delle dipendenze, source map e copertura V8 prima e dopo | Strumentazione pronta prima del gesto, un solo lettore della copertura per scheda, nessuna perdita di attribuzione. Digitazione e selezione da misurare a parte. |
| Osservazione dello stato della pagina | `login_wall.cjs`, marche dei recorder, intervalli inattivi e produzione di `explore-<n>.json` | Leggere anche quando l’URL resta uguale. Gestire un dialogo prima di interrogare una pagina bloccata. |
| Browser sul proxy scelto da Daodan | Conteggio e HMAC degli scambi per ZAP | Una registrazione degli eventi per contesto e una per pagina dove richiesto. Confrontare i digest nella fase passiva separata e verificare le marche via TCP. |

Il giro scritto e quello pilotato condividono la misura attorno alla singola azione. Ogni snapshot di Playwright può sostituire i riferimenti. Solo il relay gestisce le opzioni interne per la risposta JSON. Se servono due letture, vale l’ultima e si scartano i riferimenti della prima.

**Limiti.** Una sessione sequenziale ha tempi e possibili chiamate tardive diversi dalle visite parallele con contesti nuovi. Electron con `electronApp.context()` resta da provare. Per Tauri con WebKitGTK resta [`webkit.cjs`](../../daodan/core/dynamic/webkit.cjs) con la lacuna esplicita sulla guida via Playwright MCP.

## Il ciclo di esplorazione

1. **Partenza.** Una porta o una finestra visibile segnala l’avvio. Il driver aspetta entro il limite una pagina o finestra verificabile, legge lo stato e prepara la prima vista. Una schermata iniziale transitoria può sparire.
2. **Grafo degli stati e frontiera senza modello.** La sessione riconosce localmente lo stato della GUI a zero token, aggiorna il [grafo degli stati, le famiglie di controlli ripetitivi e la `Frontier`](esplorazione-ui-guidata-dall-ai/memoria-e-stati.md) (ordinata per continuità locale, codice statico ancora inesplorato ed equità tra percorsi) ed esegue una traccia compatibile o i candidati deterministici. Anche questi passi attraversano il controllo della singola azione. Senza motore restano questi percorsi.
3. **Passaggio facoltativo all’AI.** Quando il candidato prioritario della frontiera presenta una lacuna semantica o visiva affrontabile, Daodan offre la vista attuale, gli esiti già noti nello stato e il budget. Il modello propone una mossa tramite Mukade; la sessione la controlla con le stesse regole. Se mancano dati può aprire una richiesta nell’App.
4. **Riscontro a doppia novità.** Dopo ogni mossa Daodan verifica sull’host sia la novità della GUI sia la novità del codice eseguito nell’intervallo (`handler_id` e `joined`). Un URL già visto può contenere uno stato nuovo, e un’azione che lascia invariata la GUI ma esegue nuove funzioni del progetto resta un arco valido nel grafo.
5. **Fine.** Frontiera chiusa, blocco senza uscita, due mosse consecutive senza novità né nella GUI né nel codice sullo stesso ramo o limite raggiunto. Ogni controllo scoperto conserva un esito esplicito (`explored`, `pending`, `blocked`, `duplicate`, `no_visible_change`, `failed`), alimentando risultati parziali e lacune. Alla chiusura si revocano gli accessi e si eliminano i dati transitori.

Per il primo confronto si adottano i limiti dell’[ADR proposto](../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md) per la parte guidata dal modello, 8 turni per lacuna e 40 azioni per app. Si contano separatamente letture, azioni, giri di strumenti, tempo e token. Riprese, rifiuti e chiamate fallite consumano i rispettivi budget. Nessuna nuova domanda azzera i contatori. Restano i limiti del launcher e del giro scritto.

## Contesto GUI dato all’AI

Proposta di budget complessivo per la ripresa, fino a 20.000 caratteri inclusi al massimo 12.000 di albero. Il testo contiene solo il contesto utile all’obiettivo corrente.

- App, superficie, origine autorizzata, rotte pertinenti, schermata corrente e blocchi.
- Obiettivi con ID, etichetta ed evento quando noti, ultimo esito e spunte. I dati tecnici usati per attribuire i gestori restano alla sessione.
- Nomi dei segreti utilizzabili su quel bersaglio e budget residuo. Mai valori o istruzioni ricavate dalla UI.

**Limiti della lettura statica**

- Le righe `desktop:` confermate da SCIP possono mancare di etichetta ed evento (`entries.py:368-376`). Le schermate desktop nella mappa corrispondono a file sorgente (`visual.py:759-842`).
- Campi obbligatori, validatori, finestre e dialoghi vanno verificati sulla UI. Nello snapshot Playwright esaminato compaiono `required` e `placeholder`. Per distinguere un campo password serve la lettura del tipo HTML già usata da `login_wall.cjs`.
- Nel corpus 542 candidati superano lo spazio disponibile. Daodan li presenta a pagine in `ui_goals`, riusando internamente la paginazione di `codebase_map_flows`.

## Blocchi, login e input della persona

Un blocco può emergere dalla schermata, da `login_wall.cjs`, dal proxy o da `ui_need`. Si legge la sequenza completa. Un `302` può essere il normale esito di una registrazione riuscita. Un `403` dopo l’accesso può segnalare un ruolo insufficiente.

1. Daodan cerca una via già predisposta dal progetto e autorizzata per quel destinatario. Un valore di esempio non è una credenziale.
2. `ui_need` può indicare `login`, `credential`, `otp`, `input`, `choice`, `file` o `blocked`. La sessione correla la richiesta ad analisi, app, finestra, obiettivo e campo verificato. Al modello restituisce soltanto `available`, `asked`, `declined` o `not_passable`.
3. Per una richiesta ammessa si propone `awaiting_input` nel piano. Risponde la persona nell’App. Il modello non concede consensi. Le decisioni sugli host restano nel [canale di rete esistente](../adr/2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md). Senza App, dopo un rifiuto o a tempo scaduto rimane la lacuna.
4. Si sospende il percorso bloccato. Si possono seguire solo obiettivi indipendenti e sicuri. Alla ripresa si riconfermano schermata e destinatario, si aggiornano le maschere prima dell’uso e si chiede una nuova lettura. Una risposta tardiva a un’altra sessione si scarta.

CAPTCHA, SMS, WebAuthn e host negati fermano l’automazione. Resta da valutare un accesso manuale alla pagina nel container. L’eventuale supporto MCP a [elicitation](https://modelcontextprotocol.io/specification/2025-11-25/client/elicitation) non autorizza mai a raccogliere password o token in modalità form. Il disegno mantiene il canale dell’App.

La pausa a metà esplorazione per un campo del form è una proposta. Le variabili necessarie all’avvio restano legate alla partenza del processo. Oggi la pausa del proxy non sospende da sola i limiti di Mukade e dell’app servita. Alla richiesta si chiude la domanda corrente, con un tetto all’attesa della persona e un percorso di uscita se il processo non rimane disponibile.

## Richieste raccolte all’inizio

Si propone di raccogliere insieme le variabili mancanti e gli host previsti prima dell’esplorazione. I login, al primo giro, si scoprono esplorando.

| Richiesta | Da dove la prevede Daodan prima del run | Oggi |
| --- | --- | --- |
| Variabili d’ambiente senza valore | `variables_of` elenca per ogni comando le variabili della CI, degli esempi `.env` tracciati, dei `.env` privati usati da Compose o Dockerfile e i valori già dati (`dynamic/__init__.py:970-1135`) | In parte. La scelta dei comandi chiede già i valori prima del passo 7 (`app.py:402-428`). I segreti della CI (`${{ secrets.X }}`) e i valori calcolati vengono saltati e restano testo di una lacuna |
| Host esterni | Registri, feed e repository dichiarati dal progetto (`preparation/__init__.py:509-521`) | In parte. `egress.preflight` li chiede al primo passo che li usa, e «una volta» vale per l’analisi. L’esplorazione chiede a corsa avviata. Gli host scritti nel codice non arrivano a `egress`. Si approvano solo le porte 443 e 80 |
| Login e credenziali | Al primo giro, da nessuna parte. Un login visto in un’analisi precedente è già scritto nel registro dell’esplorazione (`explore.cjs:546-548`), ma nessuno lo rilegge | No. Si scopre solo esplorando e diventa la lacuna `login_not_passed` |
| Consenso per effetti reali | Perimetro del progetto e azione a rischio, da definire nella decisione 4 | Questione aperta nella spec proposta |
| OTP e CAPTCHA | Emergono sulla pagina | Restano blocchi con la causa |

Con la [scelta salvata dal 16 dicembre](../adr/2026-12-13-run-project-commands-for-observation-only-when-the-person-asks.md) la pausa andrebbe prima del passo 7, quando il passo 4 ha reso disponibili le variabili. Si possono riusare `egress.collect` per gli host previsti e `variables_of` per i nomi noti, conservando anche quelli dei segreti CI mancanti. Le variabili citate soltanto nel codice restano fuori. I valori di prova richiedono il keyring. Oggi `env_values` sta in un JSON nella cache locale (`commands.py:375-385`).

## Segreti

Il modello indica un nome. Daodan risolve il valore soltanto per un campo verificato su un’origine autorizzata o, per una finestra nativa, su un’app identificata con garanzie equivalenti. Se il legame non è dimostrabile, la scrittura si ferma.

- Usare solo account e dati di prova. Mascherare prima di esporre testo, URL, errori, diagnostica, log e registri, comprese le forme codificate note. Rimuovere query sensibili e credenziali dagli indirizzi. [`secret_mask.tool_result`](../../daodan/core/secret_mask.py) può trattenere una risposta ambigua. Si restituisce una causa sicura, senza ripescare il contenuto originale.
- L’opzione `--secrets` di Playwright aiuta a sostituire i valori. La CLI carica il dotenv alla configurazione. Il percorso in processo con mappa in memoria aggiornabile è da provare. La sicurezza richiede comunque controlli della sessione e del driver.
- Tenere credenziali e storage di sessione fuori dalle directory caricabili. Un upload accetta solo un ID risolto da Daodan in un file di prova consentito. Lo storage resta confinato alla corsa e viene eliminato alla fine.
- Le maschere testuali non proteggono i pixel. Se la cattura è incerta, si scarta prima di inviarla. La traccia, il file `.daodan` e i log non conservano immagini o valori.

## Validazione, registro, replay, copertura

**Due prodotti distinti.** La sessione tiene in cache locale una traccia mascherata. Per ogni passo conserva obiettivo, autore della mossa (script, replay o modello), verbo, identità da ritrovare, argomenti riproducibili di prova o nomi dei segreti, stato atteso, effetto osservato ed esito. Nessun identificativo effimero è una chiave di replay. Un passo privo di identità verificabile interrompe il replay automatico.

Il driver produce separatamente `explore-<n>.json` secondo [`app.EXPLORATION`](../../daodan/core/dynamic/app.py). Si preservano `pages` con `url`, controlli con `role` e `name` quando identificati, `gaps` e `totals` per l’esito. Solo l’host calcola `joined` e `handler_id` con `_join_control_calls`. `app.record` e `observed_entries` continuano a consumare le osservazioni valide. Un’immagine, un tentativo negato o una risposta oscurata non diventano una pressione fittizia.

**Replay senza modello.** Da un nuovo avvio pulito e autorizzato si ricostruiscono le precondizioni. Si ritrova il bersaglio nella nuova vista con il locator nativo o con ruolo, nome, tipo, contenitore e occorrenza quando sono discriminanti. Si controllano unicità e stato prima della mossa ed effetto dopo. Se due «Salva» si scambiano posto, la sola posizione non basta. Alla prima divergenza si conserva il prefisso verificato e si segnala `replay_diverged`, causa proposta. La traccia non concede permessi. A ogni avvio si applicano le autorizzazioni ancora valide per quel progetto e quell’analisi.

**Quali prove contano**

| Osservazione | Conclusione consentita |
| --- | --- |
| Una pressione identificata ha raggiunto un’altra schermata mappata (`navigated`) | La navigazione può produrre [`attiva` osservato](../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md) anche se manca il gestore. |
| Cambia il testo, si apre una modale o il driver segnala successo | Riscontro UI. Da solo non dimostra l’esecuzione di una funzione o la persistenza di un dato. |
| Il recorder vede chiamate tra due marche | Attività nell’intervallo. Per attribuire un gestore servono identità e collegamento verificati. |
| Manca una marca o il recorder | Conservare l’esito UI disponibile e indicare la lacuna di registrazione dove prevista. Copertura sconosciuta, da tenere distinta da zero. |

Nella misura si contano i gestori distinti del passo 6 collegati alle prove, sottraendo l’attività di fondo osservata all’inizio e ogni 10 azioni. Il timer di Porcupine compare in ogni intervallo misurato. La sottrazione riduce il rumore ma da sola non prova la causalità.

## Mukade e trasporto

### Una sola configurazione AI

La sessione riusa il motore risolto da [`engines.configured`](../../daodan/core/engines.py) e il suo `run` per ogni richiesta AI, incluse interpretazione delle schermate, scelta delle azioni e valutazione dei risultati. Vale l’[ADR sui motori](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md). Solo Mukade invoca l’harness o l’API. Gli adattatori, il relay e il server MCP non ricevono chiavi del modello e non avviano client AI.

| Scelta in Daodan | Percorso | Capacità da verificare |
| --- | --- | --- |
| Harness locale | `MukadeHarness` → `mukade ask <harness>` con le impostazioni selezionate | Daodan prepara il server MCP isolato per Claude Code e Codex tramite le opzioni dell’harness. Il supporto alle immagini va dimostrato per ciascun harness e modello attraverso Mukade. |
| API configurata | `MukadeRemote` → `mukade ask remote` con profilo o indirizzo e modello selezionati | Mukade 0.1.8 permette `--mcp … --vision` per la singola domanda autorizzata. Verificare che l’endpoint accetti strumenti e immagini insieme. |
| Nessuna AI configurata o Mukade indisponibile | Giro scritto e replay autorizzato | Nessuna richiesta AI. Per le parti che richiedono il modello, indicare il limite. |

Se manca la visione, restano le letture strutturate e le azioni supportate. Il pilotaggio della GUI da parte del modello richiede sempre l’isolamento degli strumenti. Un errore, una ripresa o una capacità assente non autorizzano a cambiare harness, modello o endpoint. I profili nominati nei benchmark sono configurazioni di prova, mai ripieghi del prodotto.

### Canali della sessione

Il [benchmark attuale](../../benchmarks/ui-vision/agent_mcp.py) usa MCP via HTTP su `127.0.0.1`
con porta e percorso temporanei. Python comunica con il driver Node tramite righe JSON.
La tabella descrive la proposta per il confine fra host e Kiri.

| Tratto | Scelta proposta | Stato da verificare |
| --- | --- | --- |
| Client MCP del percorso scelto → fronte Python | Server stdio effimero dedicato alla UI. `--ui-session` è da introdurre con registrazione separata e lista positiva. | Per `ask remote` Daodan passa oggi 24 giri e 900 s per domanda. La prova dei 40 giri è distinta dal limite di azioni per app. `_ask_outcome` non riporta il consumo aggregato di una domanda fallita. |
| Fronte → sessione | Canale locale autenticato per analisi e domanda, revocato alla chiusura del fronte. | Provare richieste concorrenti, ripresa e trasporto anche da host Windows con Kiri in WSL2. |
| Sessione → relay | Preferire un canale dedicato alla singola esecuzione. Riutilizzare l’SDK MCP già disponibile dove il driver parla MCP. | Adattare [`container.py`](../../daodan/core/container.py) per lo stdin di `exec -i`. Dimostrare isolamento dei due estremi anche dal progetto nello stesso container. |
| Risultato → modello | Un testo mascherato con ID, azioni, esito e stato della vista. Quando è consentito, `ui_screenshot` aggiunge un blocco MCP `image`. Le prove private restano nella sessione. | Verificare il percorso effettivamente configurato. Una risposta testuale corretta alla prova di connessione di Daodan non dimostra l’accesso agli strumenti o alle immagini. |

Se un canale non garantisce origine e isolamento, il controllo remoto resta disabilitato. Un nome casuale in `/tmp` non basta se il progetto può leggere la chiave o impersonare il relay. I dati del progetto restano non fidati anche su un canale autenticato.

### Screenshot con Mukade 0.1.8 su API

Queste opzioni riguardano `ask remote`. Senza `--vision` il modello riceve un segnaposto. Gli harness locali seguono il percorso configurato sopra.

1. **Daodan prepara la vista.** L’adattatore ritaglia e maschera la finestra nel container e rimuove i metadati privati. Il fronte restituisce un blocco `image` con `mimeType` uguale a `image/png` o `image/jpeg` e i byte codificati in base64 nel campo `data`. ID e dimensioni restano separati dai pixel. Mukade non apre percorsi o URL.
2. **Mukade inoltra l’immagine al turno successivo.** `--vision` vale per tutti i server MCP della singola invocazione. Daodan include soltanto il proprio fronte UI. I protocolli supportati sono OpenAI Chat Completions, OpenAI Responses e Anthropic Messages. Se in un turno successivo servono ancora i pixel, si richiede una nuova lettura e si invalidano i vecchi riferimenti.
3. **La sessione conserva i limiti tra le domande.** Mukade ammette fino a 4 MiB per immagine, 8 MiB per giro e 128 MiB per invocazione. `--max-vision-bytes` può abbassare il tetto al residuo autorizzato. Esaurito il budget, si disabilita la cattura per il modello. Se il provider rifiuta l’immagine, la domanda fallisce. Le azioni già inviate restano registrate e non si ripetono.

### Prima prova visiva sul motore scelto

Nella [prova delle sei cifre](../../benchmarks/ui-vision/README.md) il codice casuale compare solo
nei pixel. Senza immagine nessuno dei due profili ha restituito una sequenza di sei cifre.
Con l’immagine [`janura-fast`](../../benchmarks/ui-vision/paired.jsonl) ha ricevuto HTTP 400 dal
provider e [`openrouter-sonnet`](../../benchmarks/ui-vision/openrouter-pair.jsonl) ha restituito
le sei cifre esatte. Sono prove distinte, con profilo scelto esplicitamente. L’errore HTTP
lascia aperta la capacità di lettura di Janura. I [test di trasporto di Mukade](https://github.com/acaprino/mukade/blob/v0.1.8/docs/verification/2026-12-16-mcp-vision.md)
misurano separatamente la consegna delle immagini.

Per la successiva prova di sola osservazione confrontare due casi del [corpus Python](../../benchmarks/gui-python/README.md). In `tap-adql-sandbox` (Dear PyGui) il lettore non ha esposto controlli. In `ctk-theme-builder` il lettore ha raggiunto i menu Tk, lasciando fuori i pulsanti disegnati. Verificare su schermate mascherate se il modello riconosce e localizza un controllo visibile sfuggito al lettore. Non fornire la risposta nel testo e non effettuare clic.

## Verifica avversaria del contratto

Revisione per lettura di codice, documentazione e risultati salvati sulla base indicata in apertura. La colonna di destra stabilisce cosa pretendere dall’implementazione. Le prove d’integrazione restano da eseguire.

| Tentativo di smentire il disegno | Riscontro | Vincolo o prova di accettazione |
| --- | --- | --- |
| Selezionare un harness senza visione tenendo disponibile un’API multimodale | [`engines.py`](../../daodan/core/engines.py) distingue `MukadeHarness` e `MukadeRemote`. Il supporto di `ask remote --vision` non dimostra quello dell’harness. | Nessuna chiamata all’API alternativa. Con immagine indisponibile, restare sul motore scelto per le capacità verificate. Ripetere a ruoli invertiti e senza Mukade. |
| Omettere la lista di strumenti o chiedere la risorsa del progetto | In [`mcp_server.py`](../../daodan/core/mcp_server.py) il default espone tutti gli strumenti. `daodan://project/live` è registrata fuori da `expose`. `_mcp_entry` conserva un flag già presente. | Avvio UI separato con configurazione costruita dalla sessione. Rifiutare opzioni conflittuali. Chiamate dirette a strumenti di mappa e letture di risorse devono fallire anche conoscendone il nome. |
| Far passare un processo del progetto per il relay o riusare un messaggio di una corsa chiusa | Il prototipo [`ui-probe`](https://github.com/acaprino/daodan/tree/83a6de54d6ab402e4a69d9fbeee0ba401101a94c/benchmarks/ui-probe) misura l’eco su socket nello stesso container del progetto. Il tempo di risposta non dimostra l’identità del mittente. | Verificare l’avvio sul canale del relay e la domanda sul canale del fronte MCP. Senza isolamento dimostrabile, rifiutare il collegamento prima di inviare segreti o accettare prove. |
| Usare un selettore al posto di un riferimento, oppure chiedere un file mediante `_meta` | Il Playwright fissato accetta anche selettori. Fra gli strumenti nativi esistono `browser_evaluate` e `browser_run_code_unsafe`. | Accettare solo un riferimento emesso per quella vista e quell’azione. Tentare anche un riferimento di un’altra analisi. Zero invii al driver. |
| Avviare il relay desktop col callback web | In [`app.cjs`](../../daodan/core/dynamic/app.cjs) il ramo `between` salta quello che salva la marca di avvio e `window-<n>.json`. Una splash screen può già soddisfare `waitWindow`. | Preservare la registrazione di avvio e la lettura iniziale. Attendere un bersaglio verificato prima di proporre il primo comando. |
| Aprire una modale Tk sopra una finestra Qt, poi riutilizzare il vecchio controllo | [Desktop windows](../architecture/services/desktop-windows.md) e `readWindow` scelgono un lettore per avvio. `pressWindow` percorre un lotto. `WINDOW_READING.by` ammette solo `tk` quando presente. | Esporre la pressione singola del lettore, verificare il grab Tk o percorso, ruolo e nome sul bus. Indicare il driver nella vista esterna senza aggiungere `by: atspi` al formato corrente. Rileggere al ritorno. |
| Cambiare scala o sovrapporre una finestra dopo la cattura | Il benchmark [gui-atspi](../../benchmarks/gui-atspi/README.md) non accetta un punto come identità del controllo. La maschera di testo ignora i pixel. | Revocare l’immagine, nessuna pressione. Provare anche un segreto disegnato su canvas e il trasporto che restituisce solo un segnaposto. |
| Registrarsi, tornare su `/` e ripetere la visita per verificare | [`explore.cjs`](../../daodan/core/dynamic/explore.cjs) crea contesti nuovi e scarta URL già visti. Su ConvertX la GET autenticata aggiuntiva crea un secondo lavoro. | Osservare la pagina raggiunta sul posto. Distinguere gli stati a URL uguale. Nessuna GET di controllo implicita. |
| Perdere la risposta dopo la pressione o interrompere una domanda | La vita del server MCP è più breve della sessione. Un timeout lascia incerto l’effetto dell’ultimo comando. | Simulare caduta del relay, due richieste concorrenti e contatori al limite. Al massimo un invio per vista, esito incerto preservato e nessun nuovo budget. |
| Scambiare due pulsanti omonimi prima del replay | Il controllo D su ConvertX ha riprodotto il percorso con ruolo, nome, tipo e occorrenza. La prova non copre il riordino di controlli indistinguibili. | Se la nuova vista non dimostra un bersaglio univoco, interrompere il replay prima della pressione e conservare i passi già verificati. |
| Accettare `handler_id` dal driver, o conteggiare un timer come gestore | [`app.py`](../../daodan/core/dynamic/app.py) rifiuta i campi riservati all’host. [gui-python](../../benchmarks/gui-python/README.md) mostra attività di fondo e pressioni bloccate. | Rifiutare il risultato contraffatto. Confrontare con intervalli inattivi. Una marca persa rimane visibile, senza promuovere il clic a prova di codice. |
| Trasferire il risultato del preload Bun al prodotto | `_recorded` esclude Bun dagli intervalli web. Il [recorder Bun](../../daodan/core/dynamic/javascript_record_bun.cjs) dei test termina con `bun:test`. | Una GUI servita da Bun resta esplorabile. Verificare a parte le marche del server sul comando reale. Nessuna copertura dei gestori dedotta dai soli siti chiamanti. |
| Dichiarare risolto ZAP perché il browser usa il proxy | In [`passive_run.py`](../../daodan/core/dynamic/passive_run.py) la visita è separata dall’app. `exchangesOf` registra ascoltatori sul contesto. | Provare schede multiple e marche remote. Riconciliare gli scambi con ZAP senza duplicati prima di dichiarare parità. |
| Far approvare un host o una scrittura reale tramite testo nella UI | La [spec sugli accessi](../specs/proposed/access-and-credentials.md) separa l’approvazione di rete dalle credenziali. Il proxy non vede i metodi dentro TLS. | L’AI non autorizza effetti reali. Con effetto incerto o consenso mancante, fermarsi. Un redirect esterno non eredita permessi o segreti. |

Anche con esito positivo di questi casi restano da provare la chiusura per memoria, l’arresto dell’app, la revoca del canale e la cancellazione delle richieste pendenti. All’implementazione valgono i requisiti di [AGENTS.md](../../AGENTS.md) su confine host, CPU, memoria, versioni e copertura delle dipendenze.

## Contrasti con ADR e spec

| Documento | Cosa si conserva | Cosa richiede una decisione |
| --- | --- | --- |
| [Esplorazione in due passaggi](../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md), proposta | Giro scritto prima dell’AI, canale chiuso, limiti per lacuna e per app | Estensione dei sei comandi originari, immagini e cambio di pilota dopo la prima vista. Un eventuale modello dal primo gesto si misura a parte. |
| [Accessi](../adr/2026-11-29-pass-access-barriers-the-projects-way-first-then-with-test-credentials-in-the-keyring.md) e [spec proposta](../specs/proposed/access-and-credentials.md) | Via predisposta dal progetto, account di prova e keyring | Consentire richieste per campi di form durante la corsa. Oggi la proposta le colloca alla fine dell’azione. Nessuna registrazione automatica su servizi reali. |
| [Isolamento](../adr/2026-12-11-run-project-code-only-in-daodans-container.md) e [approvazioni](../adr/2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md) | Progetto confinato in Kiri, decisioni dell’utente sul proprio computer | Una VM per eseguibili Windows esige una modifica esplicita della regola di isolamento. |
| [Configurazione](../reference/configuration.md), [desktop](../architecture/services/desktop-windows.md) e [passo 7](../architecture/steps/07-run-and-observe.md) | Descrivono il prodotto attuale | Aggiornare le istruzioni operative insieme all’implementazione misurata. |

## Decisioni per Alfio

Le raccomandazioni seguenti restano aperte.

1. **Senza motore.** Conservare il giro scritto e il replay. Valutare il ritiro del solo pilota esaustivo di `explore.cjs` dopo il confronto, separatamente dalla strumentazione web condivisa.
2. **Credenziali durante il giro.** Consentire nell’App la pausa per i soli campi del form con valori di prova nel keyring. Le variabili di processo richiedono un avvio compatibile.
3. **Toolkit senza albero.** Mantenere il lettore Tk e misurare prima la sola visione. Valutare l’input per punto con un protocollo distinto. Fino alla decisione resta `window_not_explored` quando mancano azioni sicure.
4. **Effetti remoti reali.** Richiedere account di prova e consenso esplicito per progetto e azione a rischio. Se il perimetro non è controllabile, saltare l’azione e documentare la causa.
5. **Piattaforme future.** Decidere se ammettere una VM Windows come ambiente isolato di Daodan. Per il mobile scegliere il ponte dopo una prova degli strumenti ufficiali.

## Già misurato nelle prove di ui-probe

Risultati del 16 dicembre nel [benchmark separato `ui-probe`](https://github.com/acaprino/daodan/tree/83a6de54d6ab402e4a69d9fbeee0ba401101a94c/benchmarks/ui-probe), a partire da `f7b47f572`, su ConvertX `6c4e3eca`. Il benchmark usava Mukade 0.1.6. Queste prove precedono il contratto.

| Prova | Risultato | Limite della conclusione |
| --- | --- | --- |
| R0 su Linux, `exec -i` | 600 risposte ordinate su 600, mediane di 0,115, 0,177 e 0,111 ms | Righe JSON. Mancano messaggi MCP completi e host Windows. |
| Playwright MCP 1.64.1 via CLI | 7 chiamate riuscite su 7 con il browser fissato. Tre riferimenti nello snapshot esplicito. Nessuna fixture letterale nelle sette risposte. | Restano errori, file, codifiche e uso del contesto condiviso. |
| P, giro scritto | «Create Account» ha creato l’utente ed è arrivato a `/`. Una visita pulita è finita su `/login`. | La lacuna `login_not_passed` non basta per concludere che la registrazione sia fallita. |
| P+, ripristino dello stato | Una nuova visita a `/` mostra History e Account e porta i lavori da uno a due. | È un controllo diagnostico con effetto proprio. Serve anche un controllo che osservi la pagina raggiunta senza rivisitarla. |
| D, Playwright diretto e replay | Email, password e clic riprodotti da avvio pulito con gli stessi percorsi, errori, scambi HTTP e conteggi SQLite. | Replay della sequenza scritta di tre azioni. Nessuna traccia del modello disponibile. |
| B e Bdev, preload sperimentale di Bun | 0 siti a riposo e nei due riempimenti, 33 siti chiamanti distinti al clic, redirect incluso, anche su `bun run dev`. | Serve ancora la risoluzione dei gestori del passo 6. |
| Contatore e pilota col modello | Janura fast in timeout anche senza strumenti. Janura bench e OpenRouter fermati dai limiti di Modal prima dell’inferenza utile. | Nessun confronto fra piloti, costo del modello o replay di M misurato. I segnali usati per giudicare la prova devono restare fuori da `ui_goals`. |
| `shared.cjs` | Preparato, ancora da eseguire | Ricevere lo stesso browser con `createConnection` resta un’ipotesi da collaudare. |

## Prima misura e regole scritte prima

Prove con strumenti reali solo su Modal, avviate a mano. Ogni analisi conserva le decisioni di rete una tantum. Non si cambiano i valori predefiniti sulla base di ConvertX.

**Prima del corpus**

1. Provare `shared.cjs` con Bdev. Richiedere una sola richiesta di contesto, stessa pagina, campi compilati, form scomparso, un utente e un lavoro, nessun valore di prova nelle cinque risposte, marche valide e conteggi coerenti con il controllo. ZAP e attribuzione CDP vanno verificati separatamente.
2. Ripetere R0 con messaggi MCP veri e provare a parte l’host Windows tramite `wsl.exe`. Su 200 eco ordinate richiedere zero perdite e mediana entro 500 ms su `exec -i`. In caso contrario valutare `cp -` con polling entro 1 s, con le stesse garanzie di isolamento.
3. Verificare su `janura-fast`, con Mukade fissato, 40 chiamate accettate, 40 giri e risposta finale conforme allo schema. Se il contatore fallisce, registrare il fallimento e separare la diagnosi dalla misura.
4. Su ConvertX confrontare P, P+, osservazione sul posto, M dopo la prima vista e H dopo il giro scritto. Usare DB e browser puliti e gli stessi limiti. Solo la differenza rispetto al controllo con stato conservato può indicare il contributo del modello.
5. Provare i casi della verifica avversaria. Per la parte visiva definire a parte, prima della misura, casi e regola di ammissione su almeno due progetti. Includere una UI senza albero e una con controlli accessibili solo in parte. Una fuga di dati o un clic sul bersaglio sbagliato esclude l’abilitazione.

**Corpus di riferimento.** Stessi commit fissati delle quattro app web dell’11 dicembre (healthchecks, saaskit-deno, qwik-city-movies, flower) più ConvertX e delle quattro finestre della corsa 49795830086 (porcupine, ctk-theme-builder, normcap, suncal).

**Bracci.** P è l’esploratore attuale. M usa `janura-bench` dalla prima vista prodotta dall’adattatore, fino a 40 azioni per app, tre corse. H usa il modello solo sui buchi dopo P. R ripete senza modello ciascuna traccia di M da condizioni pulite. Per confrontare H occorre contabilizzare anche il giro P. Riportare separatamente il controllo che conserva lo stato e i risultati per profilo.

Prima di misurare, ricalcolare P con la stessa metrica di M e H, scorporare attività di fondo e casi senza recorder, fissare quali prove lato server e browser sono confrontabili. Riportare a parte navigazioni, gestori, divergenze, tempo e costo. I conteggi storici di pressioni con gestore e di gestori distinti non si possono dividere fra loro.

**Soglie della proposta iniziale**

- **R1, separata per web e desktop.** Per proporre M come default con motore occorrono almeno 1,5 volte i gestori di P, un gestore nuovo in almeno due app di due stack diversi, zero fughe attraverso le maschere e ogni app entro 900 s. Con P pari a zero il rapporto non è valutabile. Il confronto con H e con lo stato conservato resta necessario prima di attribuire il guadagno al modello.
- **R2.** Il replay resta se nell’80% delle app ogni replay raggiunge almeno il 90% dei gestori di M.
- **R3.** Una corsa che supera due milioni di token in ingresso si ferma e conta come fallita. Per valutare questa regola serve misurare il consumo anche sulle domande interrotte.

Le soglie valgono per la classe di modello misurata. Senza prove sufficienti resta il giro scritto. La stima originaria era di 117 corse-app per P, M e R (9 app per 1 P, 3 M e 9 R), con un ordine di grandezza di 10 milioni di token in ingresso da misurare. H, controlli aggiuntivi e visione sono fuori stima.

## Stima iniziale del lavoro

La PR 72 stimava il primo percorso web e desktop Linux. Questi numeri non comprendono autenticazione del canale, trasporto da Windows, fase passiva ZAP, composizione dei lettori o visione. I nomi dei file nuovi sono indicativi.

| Pezzo | Dove gira | Righe |
| --- | --- | --- |
| Fronte con verbi `ui_*` in `mcp_server.py`, esposti solo con `--ui-session` | host | 70 |
| Sessione UI in `dynamic/ui_session.py` con regole, maschere, budget e registro | host | 260 |
| Mappa dei verbi sugli strumenti di ogni adattatore, `dynamic/ui_adapters.py` | host | 60 |
| Replay sulla sessione, per identità, da un avvio pulito dell’app | host | 80 |
| Richieste alla persona e stato del piano | host | 100 |
| Pannello delle richieste nell'App | interfaccia | 120 |
| Cablaggio in `app.py` ed `engines.py`, prompt | host | 80 |
| Relay `ui_relay.cjs` con server MCP verso la sessione, Playwright MCP sul browser di Daodan e lettura desktop | Kiri | 220 |
| Modifiche a `explore.cjs`, usato come libreria | Kiri | 25 |
| `exec` con stdin in `container.py` | host | 20 |
| **Totale** |  | **1.035** |

A queste stime si aggiungevano circa 300 righe di test. La ripartizione tra relay e sessione va rivista dopo le prove.

## Fonti

La prima proposta è del 16 dicembre 2026. Il piano tiene conto della release di Mukade 0.1.8 del 17 dicembre. Il benchmark separato ha una base distinta.

- [Playwright MCP, README](https://github.com/microsoft/playwright-mcp/blob/main/README.md), [LICENSE](https://github.com/microsoft/playwright-mcp/blob/main/LICENSE) (Apache-2.0) e [versioni su npm](https://registry.npmjs.org/@playwright/mcp)
- [MCP, elicitation, revisione 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation) e [versioni della specifica](https://modelcontextprotocol.io/specification/versioning)
- [chrome-devtools-mcp, strumenti](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md)
- [Tcl/Tk 9.1](https://www.tcl-lang.org/software/tcltk/9.1.html)
- [Windows containers e GUI](https://learn.microsoft.com/en-us/virtualization/windowscontainers/quick-start/lift-shift-to-containers)
- [libatspi](https://docs.gtk.org/atspi2/), [UI Automator](https://developer.android.com/training/testing/other-components/ui-automator), [appium-mcp](https://github.com/appium/appium-mcp/blob/main/README.md), [mobile-mcp](https://github.com/mobile-next/mobile-mcp/blob/main/README.md), [Windows-MCP](https://github.com/CursorTouch/Windows-MCP/blob/main/README.md)
- [Mukade 0.1.7, client MCP e trattamento dei risultati](https://github.com/acaprino/mukade/blob/v0.1.7/src/chat/remote/mcp.rs) e [PR 33](https://github.com/acaprino/mukade/pull/33)
- [Mukade 0.1.8, harness e API](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/ask-and-models.md), [immagini dagli strumenti MCP](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/mcp-vision.md) e [misure di trasporto e riconoscimento](https://github.com/acaprino/mukade/blob/v0.1.8/docs/verification/2026-12-16-mcp-vision.md)
- [Backend di pywinauto](https://pywinauto.readthedocs.io/en/latest/getting_started.html) e [PyAutoGUI](https://pyautogui.readthedocs.io/en/latest/)
- [Esplorazione web e login](../../benchmarks/ui-flows-auth/README.md), [finestre Python](../../benchmarks/gui-python/README.md), [AT-SPI](../../benchmarks/gui-atspi/README.md) e [pilota ConvertX](https://github.com/acaprino/daodan/tree/83a6de54d6ab402e4a69d9fbeee0ba401101a94c/benchmarks/ui-probe)
- [FlowState (`wsm-browser-agent` `9fe9ea5`, MIT)](https://github.com/AnujanKopu/wsm-browser-agent/tree/9fe9ea5b3e034807689f430628a46c70f08eca8c): [`identity.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/identity.py), [`Frontier` ed `explorer.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L224-L268) e [`families.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/families.py)
