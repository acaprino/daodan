# 1 · Dal form alla conferma

[← Agente UI](README.md) · [L3 · Architettura](../../README.md#services) · [Contratto MCP →](contratto-mcp.md)

**Quando entra in gioco Mukade?** Nel caso `web-partial`,
Daodan avvia Chromium con una pagina sintetica senza rete. Lo script invia il form
una volta. Playwright legge la scheda risultante. Solo dopo aver convalidato questa lettura
il benchmark invia l’obiettivo a Mukade.

## Chi tiene aperta la pagina

| Passaggio | Responsabile | Cosa conserva |
| --- | --- | --- |
| Avvio e invio | [`explore.cjs` · `explore`](../../../../daodan/core/dynamic/explore.cjs) e [`session.cjs` · `pilot.onArrival`](../../../../benchmarks/ui-vision/session.cjs) | La visita e la stessa scheda dopo l’invio. Il benchmark fornisce la funzione di consegna. |
| Lettura | [`ui_buttons.cjs` · `attach`](../../../../daodan/core/dynamic/ui_buttons.cjs) e [`agent.cjs` · `web`](../../../../benchmarks/ui-vision/agent.cjs) | I riferimenti Playwright e, se serve, il canvas originale. |
| Autorizzazione | [`ui_agent.py` · `Session`](../../../../benchmarks/ui-vision/ui_agent.py), [`ui_memory.py`](../../../../benchmarks/ui-vision/ui_memory.py) e [`ui_planner.py`](../../../../benchmarks/ui-vision/ui_planner.py) | Obiettivo, permessi, grafo degli stati in memoria, registro per controllo, `Frontier` e limiti. |
| Scambio con il motore | [`agent_probe.py` · `run_loop`, `ask`](../../../../benchmarks/ui-vision/agent_probe.py) e [`agent_mcp.py` · `serve`](../../../../benchmarks/ui-vision/agent_mcp.py) | Un server MCP temporaneo e una singola invocazione di Mukade per il compito. |
| Verifica | [`ui_guided.py` · `matches`](../../../../benchmarks/ui-vision/ui_guided.py) e [`agent_probe.py` · `verdict`](../../../../benchmarks/ui-vision/agent_probe.py) | Gli eventi osservati, l’esito visibile e la traccia degli strumenti da confrontare. |

## Cinque richieste, tre clic

Questa traccia storica usa l’obiettivo `Save a weekly subscription to reports.`.
Il benchmark attuale usa un [obiettivo di esplorazione aperta](contratto-mcp.md#obiettivo-e-prompt).
La tabella abbrevia gli ID e le chiamate, mantenendo le etichette della
[pagina di prova](../../../../benchmarks/ui-vision/session.cjs).

| Turno | Richiesta tramite Mukade | Risultato restituito | Chiamate rimaste |
| --- | --- | --- | ---: |
| 1 | `ui_snapshot` | La prima lettura già pronta, `s1`. I pulsanti sono News, Reports e Offers. | 7 |
| 2 | `ui_click(s1, r1)` | Dopo Reports, `s2` offre Daily, Monthly e Weekly. | 6 |
| 3 | `ui_click(s2, r2)` | Dopo Weekly, `s3` mostra il titolo «Reports · Weekly». Il solo pulsante nativo è Cancel. | 5 |
| 4 | `ui_screenshot(s3)` | La vista `s4` contiene ancora Cancel. Un blocco immagine separato mostra Save. Nessun clic. | 4 |
| 5 | `ui_click_point(s4, i1, 320, 50)` | Playwright rilegge la pagina. La vista `s5` riporta «Weekly Reports saved» e nessuna azione. | 3 |

Il simulatore risponde `DONE`. La risposta finale non consuma un’altra chiamata a uno strumento.
Il benchmark raccoglie gli eventi, controlla la chiusura delle visite e [assegna il risultato](verifica.md).
Le coordinate della tabella appartengono solo alla pagina sintetica.

## Lo stesso obiettivo su Tkinter

In `tk-partial` Daodan apre una finestra di prova su uno schermo privato. Il lettore Tk
trova Reports e Weekly. Alla terza schermata vede solo Cancel. Il [driver comune](../../../../benchmarks/ui-vision/agent_driver.cjs)
accetta la richiesta di un ritaglio da 240 × 100 pixel. L’[adattatore desktop](adattatore.md#finestre-python)
traduce il punto nel sistema di coordinate della finestra e verifica il callback di Save.
La sessione conserva lo stesso obiettivo e gli stessi limiti. Al posto delle visite del browser
il valutatore controlla quali lettori hanno agito e se la finestra si è chiusa.

## Che cosa ricorda la sessione

**Una vista vale per una sola richiesta.** Ogni osservazione ha un nuovo `snapshot_id`.
Anche la sola cattura fa scadere la vista precedente. La sessione serializza le richieste e
consuma la vista prima di contattare il driver. Due richieste concorrenti sullo stesso ID
possono produrre al massimo un gesto.

**Uno stato può sopravvivere a più viste.** [La memoria](../../../../benchmarks/ui-vision/ui_memory.py)
distingue una pagina dalla sua modale e una lista vuota dalla stessa lista con una selezione.
Confronta struttura, controlli, testo e, quando disponibile, l’impronta locale del ritaglio.
La somiglianza serve a riconoscere una schermata già visitata. Il [controllo prima del clic](adattatore.md#prima-di-premere-un-punto)
richiede ancora la vista corrente e il ritaglio identico.

**Il pianificatore ordina i controlli aperti.** La [logica ispirata a FlowState](../../../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md)
dà priorità alle azioni locali difficili da recuperare, poi al codice raggiungibile ancora
inesplorato quando la mappa è disponibile. Distribuisce i tentativi tra percorsi.
Un ritorno richiede una sequenza di azioni esplicitamente ripetibili con destinazione verificata.
Nel benchmark `frontier` esegue il primo riferimento consigliato, mentre nelle due modalità con
Mukade la scelta spetta al modello. I permessi e la verifica degli esiti sono comuni.

**Una sessione, due autori (sperimentale).** In `explore(advisor)` guida il pianificatore e presta
la sessione a Mukade solo su una schermata dove non sa scegliere: un ritaglio che il lettore nativo
non legge (`visual_gap`) o solo azioni di annullamento (`abort_only`). Il prestito finisce alla prima
vista con un riferimento consigliato, dopo `TURNS` chiamate, a una chiamata rifiutata o senza progresso.
Memoria, cronologia, budget di gesti (`ACTIONS`) e orologio sono gli stessi per entrambi; ogni gesto
porta il suo autore. Una chiamata del modello dopo la restituzione non preme nulla e invalida il
prestito. Le [prove su ConvertX](../../../../benchmarks/ui-vision/convertx.md#one-session-two-authors)
riportano i numeri.

**Un clic può raggiungere codice nuovo a schermata invariata.** La sessione registra in quel
caso una transizione verso lo stesso stato e conserva la prova del codice. L’intervallo di ogni
gesto è `absent` (con la causa: nessun recorder, risposta non valida, non risolto), `empty`
(registrato senza chiamate, o solo con chiamate a riposo) o `verified`. Senza indice, le posizioni del
browser e i siti del server restano separati (`server:`). Due gesti senza progresso fermano il ciclo.
`exhausted` dice solo che dalla vista corrente non resta nulla da premere; un budget speso è `budget`.
Alla fine ogni controllo mai premuto riceve una causa e `closure` dice se il registro è davvero
completo ([come si chiude](../../../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md#come-si-chiude-il-registro)).

## Contratto del prototipo testuale

Il [primo esperimento](../../../../benchmarks/ui-vision/session.md) condivide la consegna della
scheda e il lettore di pulsanti. In [`ui_session.py`](../../../../daodan/core/dynamic/ui_session.py),
`guide(adapter, engine, goal=..., allowed=...)` invia una vista mascherata per volta. Il modello
restituisce solo `snapshot_id` e `ref`. Con `ref: null` chiede di fermarsi.

Nella [traccia testuale](../../../../benchmarks/ui-vision/openrouter-session.jsonl),
`executed` indica che il driver ha completato il comando e `verified` attesta la consegna
del clic. I [test del prototipo](../../../../tests/test_ui_guided.py) includono un pulsante
sostituito e la perdita della risposta dopo l’invio.

Nel ciclo MCP diretto ogni strumento restituisce la vista successiva. Mukade può quindi gestire
più scambi con il motore nella stessa invocazione. La sessione di Daodan continua a decidere
se ciascuna azione è ammessa.

[← Agente UI](README.md) · **[Leggi i messaggi scambiati con Mukade →](contratto-mcp.md)**
