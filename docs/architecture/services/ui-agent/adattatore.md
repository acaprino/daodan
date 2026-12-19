# 3 · Adattatori web e desktop

[← Contratto MCP](contratto-mcp.md) · [Agente UI](README.md) · [Risultati e diagnosi →](verifica.md)

**Chi sa quale elemento premere?** Ogni adattatore conserva i riferimenti della propria GUI.
La sessione espone al modello nomi temporanei come `r1`. Il [driver comune](../../../../benchmarks/ui-vision/agent_driver.cjs)
chiede all’adattatore di leggere (`observe`), premere un riferimento (`press`), catturare
un’area (`capture`) o premere un punto (`point`). Consuma la vista a ogni richiesta.

Il [registro dei lettori](lettori.md) riporta per ogni interfaccia le capacità native e visive.
Se manca il controllo desiderato, la sessione può valutare il percorso visivo anche quando
altri controlli hanno un riferimento. Su finestre reali la prova attuale richiede zero controlli.

## Dalla scheda alla sessione

Il [lettore di pulsanti](../../../../daodan/core/dynamic/ui_buttons.cjs) usa lo stesso
`controlsOf` dell’[esploratore](../../../../daodan/core/dynamic/explore.cjs). Il
[driver del benchmark](../../../../benchmarks/ui-vision/agent.cjs) aggiunge il messaggio visibile
e la disponibilità del canvas. Il processo Python convalida i campi con lo schema
[`Observation`](../../../../benchmarks/ui-vision/ui_agent.py).

| Campo interno | Significato | Verso Mukade |
| --- | --- | --- |
| `snapshot_id` | ID nuovo per ogni lettura, da 1 a 64 caratteri | Identifica la vista corrente. |
| `location` | Percorso corrente sulla stessa origine (facoltativo, fino a 256 caratteri) | Esposto se presente e registrato in `visited`. |
| `heading`, `message` | Titolo fino a 256 caratteri e messaggio visibile fino a 1.024 | Testo mascherato. Il messaggio predefinito è vuoto. |
| `buttons` | Fino a 30 etichette o oggetti `Control` (`name`, `role`, `target`, `checked`) | La sessione filtra duplicati, auto-link, azioni già provate e rotte esaurite. |
| `capture`, `point` | Capacità del lettore nella vista, entrambe disattivate per impostazione predefinita | Concorrono a determinare `actions` insieme ai permessi della sessione. |

Il [collegamento Python–Node](../../../../benchmarks/ui-vision/ui_guided.py) scambia una riga JSON
alla volta. `exchange(None)` legge la prima riga già prodotta dal driver. Il benchmark la
convalida prima di chiamare Mukade e la riusa per `ui_snapshot`. Le richieste successive
consumano la vista corrente. Alla fine `exchange(False)` chiede le prove di chiusura.

## Prima di premere un pulsante

1. **Verificare la scheda.** Il lettore richiede URL e origine attesi, una sola pagina e un
   solo frame. Navigazione, popup, dialogo o ritorno di un campo password bloccano il percorso.
2. **Offrire un riferimento.** Da `ariaSnapshotJSON` seleziona pulsanti dal nome ammesso
   e univoco. Con `getByRef` verifica che siano visibili, abilitati e di tipo `button`,
   senza associazione a un form.
3. **Ricontrollare il bersaglio.** `act` consuma la vista, confronta l’albero accessibile
   prima e dopo `click({trial: true})` e verifica di nuovo il tipo di elemento.
4. **Osservare il clic.** Il lettore richiede un solo evento con `isTrusted` e con il pulsante
   scelto nel percorso dell’evento. Restituisce l’etichetta raggiunta e la vista successiva.

## Esplorazione aperta su ConvertX

Il [driver della prova](../../../../benchmarks/ui-vision/convertx.cjs) usa Playwright,
`login_wall.cjs` e il canale comune senza sequenze prestabilite. Su ogni pagina espone tutti i
controlli operabili della stessa origine (link senza download o nuova scheda, caselle di spunta
e pulsanti non bloccati da form con file, password o campi non validi). Il lettore ordinario di
pulsanti mantiene i propri vincoli.

Nel braccio `fallback`, alla prima vista dopo il setup il driver trattiene i riferimenti nativi
dei link di navigazione e offre un ritaglio della barra dei link, risolvendo l’elemento
effettivamente colpito sotto il punto prima di tornare alla lettura nativa sulle schermate successive.

## Prima di premere un punto

Nella prova sul canvas, una richiesta di cattura produce una nuova lettura e un PNG dell’area autorizzata.
Il driver conserva l’elemento originale, i pixel, il rettangolo, la scala e l’albero accessibile.
La sessione trattiene il PNG se nel frattempo cambia lo stato nativo o il lettore revoca la cattura.

| Controllo | Quale errore intercetta |
| --- | --- |
| Vista, ID dell’immagine e limiti del punto | Coordinate riferite a un ritaglio scaduto o esterne al canvas. |
| Elemento originale ancora collegato al documento | Sostituzione del canvas con una copia anche visivamente identica. |
| Prova di clic e nuova cattura locale sullo stesso elemento | Spostamento, ridimensionamento, variazione della scala, dei pixel o dell’albero. |
| `document.hasFocus()` e `elementFromPoint` | Finestra inattiva o elemento sovrapposto al punto. |
| Evento e coordinate dopo il gesto | La pagina di prova deve registrare un solo evento con `isTrusted` alle coordinate richieste. |

La seconda cattura serve al confronto locale. **Una sola immagine passa a Mukade.**
Resta possibile un cambiamento fra l’ultimo controllo e la consegna. Per questo la verifica
continua anche dopo il clic.

## Finestre Python

Il [processo desktop](../../../../benchmarks/ui-vision/agent_adapters.py) crea uno schermo
Xvfb e un bus D-Bus privati. Riceve un ambiente minimo senza chiavi del modello, display o
profilo della persona. La [finestra di prova](../../../../benchmarks/ui-vision/desktop_fixture.py)
fornisce titolo visibile, identità, fuoco, area autorizzata ed eventi. Queste informazioni
permettono di verificare le prove anche dove il lettore nativo vede solo parte della finestra.

| Vista | Come agisce l’[adattatore desktop](../../../../benchmarks/ui-vision/agent_desktop.cjs) |
| --- | --- |
| Tkinter o GTK con pulsanti | [`readWindow`](../../../../daodan/core/dynamic/app.cjs) prova Tk e, in assenza di controlli, AT-SPI. Prima del gesto confronta la lettura completa. `pressWindow` riceve un solo controllo e ne ricontrolla percorso, ruolo e nome con il lettore originale. |
| Canvas Tk con o senza altri pulsanti | La finestra indica un rettangolo. La presenza di Cancel lascia disponibile il ritaglio. Un clic per punto vale solo dentro un elemento disegnato ammesso. La lettura successiva riprova il percorso nativo. |
| Lettori disabilitati in `tk-visual` | La finestra occupa tutto lo schermo privato. Il modello sceglie fra Light e Dark dai pixel. Il banco di prova fornisce ancora titolo e conferma visibile. |

Nelle finestre sintetiche il driver usa `ComputerDevice` di Midscene. Acquisisce il PNG,
ritaglia con `sharp` e traduce le coordinate locali in coordinate dello schermo. Prima del
gesto confronta identità, fuoco, geometria e pixel e verifica il widget sotto il punto.
Dopo il gesto richiede un solo callback e, per un punto, le coordinate effettive.
L’IA passa sempre da Mukade.

## Se la finestra reale ha zero controlli

Nella [prova in Kiri](../../../../benchmarks/ui-vision/window-vision.md) il driver
offre una sola cattura quando Tk e AT-SPI hanno finito la lettura senza trovare comandi.
Se ci sono riferimenti nativi, resta sul percorso nativo. Una lettura incompleta o più
applicazioni sullo schermo fermano la prova. Il passo 7 ordinario lascia la cattura disattivata.

Il [lettore X11](../../../../benchmarks/ui-vision/window_pixels.py) conserva in Kiri la
posizione, l’identità della finestra e l’impronta dell’area visibile. Prima di mostrare
il ritaglio a Mukade, Daodan verifica che il PNG coincida con quello autorizzato per la
revisione. Il modello sceglie un punto. Il lettore riconferma finestra, fuoco e pixel,
poi usa XTEST per inviare il clic e X RECORD per verificarne la consegna.

Per contare il gesto serve anche un cambiamento stabile fuori dall’area dei comandi,
dopo aver riportato il puntatore alla posizione iniziale. Il nome generico `Visual action`
indica un effetto visibile verificato. Solo il recorder può fornire le chiamate Python.

## Ricerca senza coordinate predefinite

Nella [prova automatica](../../../../benchmarks/ui-vision/automatic-vision.md) il lettore
riceve solo le impronte dei PNG autorizzati per la revisione. Sul display privato
sposta il puntatore senza premere, misura quali aree cambiano e ripristina la posizione.
Se la schermata iniziale è cambiata, scarta la ricerca. Dopo un clic visivo,
la ricerca si concentra sulla parte della finestra che il gesto ha cambiato
in modo stabile. Un controllo piccolo o che non reagisce al puntatore può sfuggire.

Il pianificatore conserva la precedenza sui riferimenti nativi. Se la lettura
include dei comandi, il driver la ricontrolla dopo la ricerca e prima del gesto.
Al di fuori di Kiri arrivano il conteggio dei candidati e, durante la sessione,
un identificatore opaco per l’unica corrispondenza ammessa. Ogni ritaglio richiesto
viene ricontrollato prima del passaggio a Mukade. Una vista con più corrispondenze,
o senza contenuti autorizzati, non offre la cattura. L’automatismo riguarda la
localizzazione e resta confinato al benchmark.

## Più gesti nella stessa finestra

Nella [prova con più ritagli](../../../../benchmarks/ui-vision/window-sequence.md) il
lettore confronta la schermata con le sole aree ancora autorizzate. La posizione di
un’area nell’elenco non determina l’ordine dei clic. Serve una corrispondenza univoca.
La sessione conserva la storia dei gesti, mentre ogni cattura rinnova sia la vista sia
l’identificativo dell’immagine. Un menu rimasto visibile non concede un secondo clic.

Il driver racchiude ogni pressione tra due marcatori. Daodan confronta il numero
e l’ordine delle pressioni con i passi della sessione. Se la seconda azione fallisce,
la prima può conservare la propria prova. Nel rapporto `visual.confirmed` conta i
gesti verificati, `visual.complete` indica se la sequenza ha superato i criteri
della prova e `per_press` separa le funzioni osservate per ciascun gesto.

## Che cosa torna alla sessione

Dopo un gesto il driver restituisce `status`, l’eventuale `hit` e la nuova `view`. Per un
riferimento, `hit` deve coincidere con il nome proposto. Per un punto la sessione controlla
che il nome osservato sia ammesso. Il benchmark confronta poi tutta la sequenza con quella
attesa. Se manca la risposta dopo l’invio, la sessione si ferma con `unknown`.
Una risposta tardiva sullo stesso canale non può attestare la chiusura.

## Se lavori su un altro lettore

Parti dai [lettori esistenti](../desktop-windows.md) e dal
[contratto proposto degli adattatori](../../../plans/esplorazione-ui-guidata-dall-ai.md#interfaccia-interna).
Tieni separati il controllo della consegna e la prova delle funzioni chiamate nel progetto.
Il [contatore di callback](../../../../benchmarks/ui-vision/desktop.cjs) prova solo il primo.
Il [confronto in Kiri](../../../../benchmarks/ui-vision/step7.md) aggiunge il recorder.
Sul web `onArrival` riceve una funzione di misura insieme alla scheda. Sul desktop
[`ui_window.cjs`](../../../../daodan/core/dynamic/ui_window.cjs) conserva il lettore della prima
vista. Una finestra Tk senza più pulsanti può mostrare la conferma finale. In quel caso il
lettore Tk resta quello della sessione.

Per valutare un nuovo lettore ripeti il caso «Salva» con tutti i pulsanti nativi, con il solo
«Annulla» nativo e con entrambi i comandi disegnati. Verifica anche il rifiuto dopo un cambio
di finestra. L’assenza di riferimenti lascia alla sessione la decisione sui permessi visivi.

[← Contratto MCP](contratto-mcp.md) · [↑ Agente UI](README.md) · **[Capire il risultato →](verifica.md)**
